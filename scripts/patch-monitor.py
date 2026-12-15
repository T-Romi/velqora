#!/usr/bin/env python3
"""Patch LXQt 2.1 monitor auto-load only; fail on an unexpected upstream source."""
import re
import sys
from pathlib import Path


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Unexpected LXQt monitor source: {old[:90]}')
    return text.replace(old, new, 1)


def transform(text):
    # Each attempt gets a fresh snapshot; a rejected profile must not modify
    # the next candidate. Old profiles are read in most-recent-first order.
    text = replace_once(text, 'applySettings(configOp->config(), monitors)',
                        'applySettings(configOp->config()->clone(), monitors)')
    text = replace_once(text, 'for(const MonitorSavedSettings& o : std::as_const(monitorsSavedSettings)) {\n                        ok = applySettings(configOp->config(), o.monitors);',
                        'for(auto it = monitorsSavedSettings.crbegin(); it != monitorsSavedSettings.crend(); ++it) {\n                        ok = applySettings(configOp->config()->clone(), it->monitors);')
    # A DRM change event can arrive with temporarily absent outputs or modes.
    # Never synthesize a new configuration in response to an automatic load.
    pattern = r'                    if\(!ok\) \{\n                        // Saved configs can not be applied\n.*?\n                    \}'
    text, n = re.subn(pattern, '                    if(!ok) {\n                        qWarning() << "Velqora: no matching saved monitor profile; keeping current display configuration";\n                    }', text, flags=re.S)
    if n != 1:
        raise ValueError('Unexpected LXQt automatic fallback block')
    # Mode IDs can change or be reused after sleep. Prefer the stored physical
    # mode (resolution/rate), reject incomplete matches for active outputs.
    text = replace_once(text, '#include <QCoreApplication>', '#include <QCoreApplication>\n#include <cmath>')
    start = '                // output->setCurrentModeId could fail. KScreen sometimes changes mode Id.'
    end = '\n            }\n        }\n        if(!outputFound)'
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError('Unexpected LXQt mode selection block')
    a = text.index(start)
    b = text.index(end, a)
    text = text[:a] + '''                if (monitor.enabled) {
                    KScreen::ModePtr chosen;
                    const bool hasStoredMode = monitor.currentModeWidth > 0 &&
                                               monitor.currentModeHeight > 0 &&
                                               monitor.currentModeRate > 0;
                    const auto modes = output->modes();
                    for (const auto &mode : modes) {
                        const bool matches = hasStoredMode
                            ? (mode->size().width() == monitor.currentModeWidth &&
                               mode->size().height() == monitor.currentModeHeight &&
                               std::abs(mode->refreshRate() - monitor.currentModeRate) < 0.05)
                            : mode->id() == monitor.currentMode;
                        if (!matches)
                            continue;
                        if (!chosen || mode->id() == monitor.currentMode)
                            chosen = mode;
                        if (mode->id() == monitor.currentMode)
                            break;
                    }
                    if (!chosen)
                        return false;
                    output->setCurrentModeId(chosen->id());
                }''' + text[b:]
    text = replace_once(text, '    if (KScreen::Config::canBeApplied(config))\n        KScreen::SetConfigOperation(config).exec();\n    else\n        return false;\n\n    return true;',
                        '    if (!KScreen::Config::canBeApplied(config))\n        return false;\n    return KScreen::SetConfigOperation(config).exec();')
    return text


if __name__ == '__main__':
    p = Path(sys.argv[1])
    p.write_text(transform(p.read_text()))
