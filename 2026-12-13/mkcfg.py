#!/usr/bin/env python3
"""mkcfg.py <codex_home> <tag> <mode: custom|openai> [extra toml lines...]  -> writes config.toml pointing at the local mock"""
import sys, os
home, tag, mode = sys.argv[1:4]; extra = sys.argv[4:]
url = f"http://127.0.0.1:18190/t/{tag}/v1"
L = ['check_for_update_on_startup = false', '[analytics]', 'enabled = false', '[feedback]', 'enabled = false']
top = []
if mode == "custom":
    top += ['model = "gpt-5.5"', 'model_provider = "mock"']
    tail = ['[model_providers.mock]', 'name = "mock"', f'base_url = "{url}"', 'env_key = "MOCK_KEY"', 'wire_api = "responses"']
else:
    top += ['model = "gpt-5.5"', f'openai_base_url = "{url}"', 'forced_login_method = "api"']
    tail = []
top += [e for e in extra if not e.startswith("[")]
tbl = [e for e in extra if e.startswith("[")]
txt = "\n".join(top + L + tail) + "\n" + "\n".join(x.replace("\\n", "\n") for x in tbl) + "\n"
txt += f'[projects."/workspace/harness-series/2026-12-13/proj"]\ntrust_level = "trusted"\n'
os.makedirs(home, exist_ok=True); open(os.path.join(home, "config.toml"), "w").write(txt)
print(txt)
