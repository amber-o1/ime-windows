ime-windows M5 (0.18.0.0-m5) - README
=====================================

What's in this release
----------------------
* Weasel (小狼毫) 0.18.0 runtime + rime-ice preset, GPL-3.0 (see THIRD-PARTY-NOTICES.md).
* M2+M3 rule/generation fixes: emoji candidates off by default, 3 whole-sentence
  hypotheses, abbreviation aliases (上海/sh, 邮箱/yx, 你好/nh, 中国/zg),
  auto-generated typo alias table (58,861 lines), lowercase English tech words
  (en_mixed) for mixed Chinese/English sentence input.
* M4 quick fixes: extra typo aliases 明天见/mingtianjia, 中国/znogguo.
* Internal evaluation (163 dev+test cases): 144/163 without grammar model.

Optional grammar model (separate download)
------------------------------------------
"wanxiang-lts-zh-hans.gram" (384 MB, CC-BY-4.0) is an OPTIONAL component that
raises sentence accuracy to 156/163 and mainly fixes homophone word choice in
long sentences. Download and run:
    ime-windows-0.18.0.0-m5-grammar-wanxiang-setup.exe
It writes the model to %APPDATA%\Rime, enables the grammar keys in
rime_ice.custom.yaml (backing up your previous file), and re-deploys.
See the NOTICE shown by that installer. Uninstall via Apps & Settings
("ime-windows Grammar Model (wanxiang LTS)") or
%APPDATA%\Rime\uninstall-grammar.exe.

Notes
-----
* The grammar component only auto-edits rime_ice.custom.yaml when it is
  ime-windows managed (starts with "# ime-windows"); user-managed files are
  left untouched (add the grammar keys manually; see NOTICE).
* First deployment after install may take a minute.
* All files under %APPDATA%\Rime (user dictionary, learned phrases) survive
  uninstall/reinstall of the base package.
