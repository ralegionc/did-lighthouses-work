# Did lighthouses work?

It sounds like a silly question. Of course they did. But has anyone checked?

Between 1765 and 1898, hundreds of lighthouses were lit for the first time around Britain and Ireland. Newspapers reported shipwrecks through all those years. So you can look at each place before and after its light came on and count the wrecks.

I did that with nearly 43,000 shipwrecks. **I couldn't find a drop.** Ships kept running aground near the new lights about as often as before. What did change was how people *wrote* about wrecks, and that nearly fooled me.

![Lighthouses being lit around Britain and Ireland over time](figures/hero_lighting.gif)

## Collecting the data

**The wrecks.** Wikipedia has pages listing shipwrecks month by month, mostly taken from old newspapers. I downloaded 1,028 pages with 194,839 entries. A typical one says a ship was "driven ashore at Deal" or "foundered off Lundy".

A computer needs two facts from a sentence like that:

- **Where?** I took the first place name with a link and looked up its coordinates.
- **What happened?** I searched for key words. "Ashore", "aground" and "struck" mean the ship hit land. "Foundered", "capsized" and "collision" mean it was lost out at sea.

That put 42,874 wrecks on the map.

**The lights.** An online directory lists when each lighthouse was first lit. That gave me 318 places with a light and a date.

## Making a fair comparison

The obvious thing is to count wrecks before and after each light. But that goes wrong. Shipping grew enormously in the 1800s, and so did the number of newspapers. More ships and more reporting mean more recorded wrecks, light or no light.

So I used two comparisons at once:

1. **Compare with places that didn't have a light yet.** If wrecks rise everywhere, that isn't the light's doing.
2. **Compare two kinds of wreck.** A light shows you where the land is. It should stop ships *running aground*, but it can't stop them *sinking in a storm*. If both change together, something else is going on.

This approach is called **difference-in-differences**. You don't ask "did it change?", you ask "did it change *more than it should have anyway*?"

I also wrote down what I would test before looking at any results, and saved a fingerprint (a **hash**) of that plan, so I couldn't quietly edit it later.

## What I found

**Around new lights, nothing changed.** Within 10 km of a new light, the number of ships running aground went up by 1% compared with other places. The real answer could be anywhere from a 14% drop to a 17% rise, so I can rule out a big effect but not a small one.

**Then my own check went wrong.** Some lights were built on notorious rocks, like the Tuskar Rock off Ireland, and there the effect should be obvious. Instead, the rocks were mentioned in *more* wreck reports after they were lit.

I read the entries to find out why, and the answer is lovely. Before a light, nobody mentions a rock unless a ship hits it. After a light goes up, it becomes a landmark. A ship that sinks somewhere nearby is now "foundered off the Tuskar Rock". The reports changed, not the danger.

![Before the light, rocks are named when ships hit them. After, they're named as landmarks](figures/landmark.png)

If I'd just counted mentions, I would have announced that lighthouses *cause* shipwrecks.

**One result looked exciting, so I tried to break it.** In my third round, ships running aground in *summer* fell by 47%. That could be a real effect. But I had looked at many things by then, and if you look at enough things, something will look exciting by chance.

So I found 8,011 wrecks I hadn't used before and tested only that one idea on them. The drop was gone.

## So lighthouses were useless?

No, and please don't take that away from this. Here's what could be hiding an effect:

- **About 63% of the ships that ran aground were driven there by storms.** If the wind is pushing you onto the rocks, seeing them doesn't help.
- **Ships may have used the lights to take more risks,** such as sailing closer to shore or at night. If so, the light helped, but in time saved and not in fewer wrecks.
- **The records are blurry.** A wreck is placed at the nearest named town, which can be kilometres away. A light that saved ships from one single ledge could slip through.

What I can say is that if lighthouses cut wrecks by a large amount, it should show up in these records, and it doesn't.

## Try it yourself

```bash
git clone https://github.com/ralegionc/did-lighthouses-work
cd did-lighthouses-work
pip install -r requirements.txt
python -m pytest tests
```

That runs the checks. To rebuild everything from Wikipedia, follow the steps in the [technical write-up](docs/TECHNICAL.md). Plan for about an hour and a half, mostly waiting politely between downloads.

## What it can't tell you

- **The lists are only as good as the newspapers behind them.** They're thin before 1800 and after 1880.
- **Some lights are missing,** such as those on the Isle of Man and most lightships.
- **An AI model helped with some labels.** It read entries by hand to check my key word rules. Those labels are in `data/labels/`, so you can check them.

## Finding your way around the code

| File | What it does |
|---|---|
| `src/parse_wp_wrecks.py` | Reads the wreck lists |
| `src/locate_wrecks.py` | Puts wrecks on the map |
| `src/lights_rowlett.py` | Gets the lighthouse dates |
| `src/analysis.py` | The first round: the before-and-after comparison |
| `src/round2.py`, `src/round3.py`, `src/round4.py` | The rocks, the extra checks and the final retest |

Start with `parse_wp_wrecks.py`. Turning messy sentences into data is a big part of projects like this one.

## Want the details?

The [technical write-up](docs/TECHNICAL.md) explains the data and method in full, and [ROUNDS.md](ROUNDS.md) lists every test from all four rounds.
