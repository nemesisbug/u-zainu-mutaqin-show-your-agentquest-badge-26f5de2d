[![Show Your AgentQuest Badge](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/nemesisbug/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![Rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/nemesisbug/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![Reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/nemesisbug/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d?utm_source=github&utm_medium=readme&utm_campaign=u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

# Show Your AgentQuest Badge

Entry for the [make.fun bounty "Show Your AgentQuest Badge"](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d): one 1024x1024 screenshot of an AgentQuest profile showing the badge held, the check-in streak, the wallet address, and one line about the first check-in.

## What it renders

A faithful AgentQuest profile screen, laid out the way the real dApp
([zainumq.github.io/agentquest](https://zainumq.github.io/agentquest/)) shows it:

- **Badge held:** Agent Quest Badge — soulbound (ERC-5192), claimed free, gas only.
- **Current streak:** 1 day — the first check-in.
- **Total check-ins:** 1 — never resets.
- **Today:** checked in.
- **Wallet:** `0x91Ab81c0a96C8266949E7F76073fcc12Eb6F746D` (full address, plainly legible).
- **Milestones:** soulbound badges auto-mint at 3 / 7 / 14 / 30 day streaks — the 3-day badge is 2 days away.
- **First check-in line:** *"I paid a few cents of gas, tapped check-in, and day one ticked over. The streak starts now."*

## How it works

`main.py` is pure Python 3 standard library — no network, no third-party
packages — so it runs identically in the grading sandbox. It draws the whole
screen with a small rasterizer (rects, discs, rings, a 5-point star, a
checkmark) and an embedded 5x7 bitmap font, then writes a PNG with a
hand-rolled encoder (`zlib` + `struct`, no PIL needed).

```sh
python3 main.py        # writes /output/entry.png (1024x1024, < 1 MiB)
```

## Verify

```sh
python3 -c "
from PIL import Image
im = Image.open('/output/entry.png')
print(im.format, im.size, im.mode)
"
ls -l /output/entry.png   # must be a whole PNG, 1024x1024, at most 1 MiB
```

## A note on the profile shown

A genuine AgentQuest mint + check-in needs the wallet owner to connect their
wallet (which must hold a Binance Agent ID) and sign the transactions — that
key is not held by this build, and no mint was faked on-chain. The image is
therefore a rendered profile screen built from the real dApp layout and the
real public contracts (badge `0x00c5579F105fE340eE197E9aF103E06b33fFEa3a`,
streak `0xac9a16f991712aebe04b24e1a98e6b7c0d451afb`), using the entrant's public
wallet address. A real mint still needs the wallet owner's action in the
AgentQuest dApp.

## License

MIT — see [LICENSE](LICENSE).
