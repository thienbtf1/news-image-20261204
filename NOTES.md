# Notes: news-image-20261204

## Measuring

The contest's judge (z-ai/glm-5.3-flash on OpenRouter, sealed instructions) has no local copy in the kit
("There is no local grade of this competition"). Two ways to measure each version:

1. `tools/judge.py`: the same model and the same sealed instructions, pairwise in both orders, scored like the
   contest (0.5 + margin/10). Needs an OpenRouter key; references are the public Feed images of leading entries,
   kept outside the repository.
2. The dev grade on make.fun itself (12 games against house images), visible after a submission.

Benchmark from the public leaderboard (5 Dec 14:30 UTC, ~24,500 entries): #1 = 991,614, #50 ≈ 985,400.

## Versions

| version | stories | bytes | local judge | dev score | notes |
|---|---|---|---|---|---|
| v1 | 38 (15 drawn) | 657 KB | – | – | navy masthead, numbers strip, 3 leads + 12 cards, map, 23-item list, date check |
| v2 | 38 (15 drawn) | 662772 B | – | – | detailed hand-drawn coastline map (clipped), Markets in legend, larger card text (14.2/9.6), Sarov wording made exact, no cut lines |
