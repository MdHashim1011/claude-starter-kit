# Manual install

The easiest way is the prompt in [START-HERE.md](START-HERE.md). These are the same Lean commands for doing it by hand. Everything here is free. Windows commands use winget; macOS and Linux use Homebrew, shown below.

## 1. The kit and the MdH Advanced Humanizer

```
claude plugin marketplace add MdHashim1011/claude-starter-kit
claude plugin install starter-kit@claude-starter-kit --scope user
claude plugin install mdh-advanced-humanizer@claude-starter-kit --scope user
```

## 2. Lean core

```
claude plugin marketplace add obra/superpowers-marketplace
claude plugin install superpowers@superpowers-marketplace --scope user
claude plugin marketplace add forrestchang/andrej-karpathy-skills
claude plugin install andrej-karpathy-skills@karpathy-skills --scope user
claude plugin marketplace add DietrichGebert/ponytail
claude plugin install ponytail@ponytail --scope user
claude plugin marketplace add ayghri/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd --scope user
claude plugin marketplace add guillaumemeyer/watermarks-remover
claude plugin install watermarks-remover@watermarks-remover --scope user
claude mcp add --transport http context7 https://mcp.context7.com/mcp
winget install --id Gitleaks.Gitleaks
winget install --id Google.OSVScanner
winget install --id GitHub.cli
winget install --id rtk-ai.rtk
rtk init -g
```
On macOS or Linux, replace the four `winget` lines with [Homebrew](https://brew.sh) (all four have Linux builds):

```
brew install gitleaks osv-scanner gh rtk
rtk init -g
```

## 3. The kit rules

Copy everything in [KIT-RULES.md](KIT-RULES.md), including the two marker lines, to the end of `~/.claude/CLAUDE.md`.

## 4. Full set, packs and extras

Only if you want them. Each one's command, weight and trade-offs are in [CATALOG.md](CATALOG.md).

## Verify

```
claude plugin list
gitleaks version
osv-scanner --version
rtk gain
```
Restart Claude Code, then type `/` to see the installed skills and commands.

## Uninstall

```
claude plugin uninstall starter-kit@claude-starter-kit
claude plugin uninstall mdh-advanced-humanizer@claude-starter-kit
claude plugin uninstall superpowers@superpowers-marketplace
claude plugin uninstall andrej-karpathy-skills@karpathy-skills
claude plugin uninstall ponytail@ponytail
claude plugin uninstall i-have-adhd@i-have-adhd
claude plugin uninstall watermarks-remover@watermarks-remover
claude mcp remove context7
winget uninstall --id Gitleaks.Gitleaks
winget uninstall --id Google.OSVScanner
winget uninstall --id rtk-ai.rtk
```
To remove the marketplaces too:

```
claude plugin marketplace remove claude-starter-kit
claude plugin marketplace remove superpowers-marketplace
claude plugin marketplace remove karpathy-skills
claude plugin marketplace remove ponytail
claude plugin marketplace remove i-have-adhd
claude plugin marketplace remove watermarks-remover
```
Then delete the block between the "claude-starter-kit rules" markers in `~/.claude/CLAUDE.md`. If setup made `.bak` copies of `CLAUDE.md` or `settings.json`, you can restore those instead. Handoff files live in each project's `.claude/handoff/` folder; delete that folder when you no longer need it.
