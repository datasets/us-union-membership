One American worker in ten belongs to a union, down from one in five in 1983. This dataset gives the number and share of employees who are union members every year since 1983, for the private sector and for government, and the share in each state since 2000.

Updated annually, after the US Bureau of Labor Statistics (BLS) publishes the new year's figures, usually in January or February (see Upkeep).

## What stands out

- **In the private sector, membership has fallen from 17% to 6%.** That is about one worker in 17. The number of members has dropped too, from 12 million to 7.4 million, while the private workforce has grown by more than 70%.
- **In government it is about a third.** The rate was 37% in 1983 and is 33% now. It is highest in local government, at 38%.
- **Half of all union members now work in government,** which has 15% of all employees. In 1983 a third of members did.
- **Hawaii and New York lead the states.** In 2025 a quarter of workers in Hawaii were union members, and a fifth in New York. In Arkansas, South Dakota and the two Carolinas it was under 3%.
- **Wisconsin has seen the biggest fall since 2000,** from 18% to 6%. Michigan comes next, from 20% to 13%. The rate is lower than in 2000 in 46 of the 50 states.

## Data

### data/union-membership.csv

One row per year and sector: all workers, private, public (all of government) and, from 2000, federal, state and local government.

- `employed_thousands`: employees.
- `members_thousands`, `members_percent`: union members.
- `represented_thousands`, `represented_percent`: employees covered by a union contract, members or not.
- `includes_farm_workers`: false for the private and public rows before 2000.

### data/union-membership-by-state.csv

The share of employees who are union members in each state and the District of Columbia, every year since 2000.

## Caveats

- **Members and people covered by a union are different.** In 2025, 14.7 million workers were members. Another 1.8 million were covered by a union contract without having joined, which takes the covered share to 11%.
- **Only employees count.** The self-employed are left out, even if they run their own company.
- **State figures are survey estimates.** Hawaii's went from 22% in 2022 to 26.5% in 2024 and back to 25%. A change of a point or two in one year may be chance, and states that close together can't be ranked with confidence.
- **2025 is an average of 11 months.** The survey wasn't carried out in October because of the federal government shutdown.
- **Breaks in the series.** The private and public rows leave out farm workers before 2000; with them, we work out that the private rate for 1983 would be about 16.5% rather than 16.8%. From 2000 the numbers of workers use new population estimates, so BLS [doesn't treat them](https://fraser.stlouisfed.org/title/9673/item/707725/content/txt/union2_20030225) as strictly comparable with earlier years. The survey was also redesigned in 1994, and BLS [said then](https://fraser.stlouisfed.org/title/9673/item/707717/content/txt/union2_19950209) that the figures were "not directly comparable with those for prior years".

For other countries, see [Trade Union Membership by Country](https://datahub.io/core/trade-union-density). For large strikes in the US, see [US Major Strikes](https://datahub.io/core/us-major-strikes).

## Source and licence

Source: US Bureau of Labor Statistics, union affiliation data from the Current Population Survey, published each year as [Union Members](https://www.bls.gov/news.release/union2.toc.htm). Retrieved on 23 December 2026 through the BLS [Public Data API](https://www.bls.gov/developers/). The replies are in [`archive/`](https://github.com/datasets/us-union-membership/tree/main/archive).

Licence: US public domain. The figures are the work of a US government agency, free to reuse without permission. BLS asks to be cited as the source ([copyright information](https://www.bls.gov/opub/copyright-information.htm)). The figures came through its API ([terms](https://www.bls.gov/developers/termsOfService.htm)). BLS.gov cannot vouch for the data or analyses derived from these data after the data have been retrieved from BLS.gov.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/us-union-membership/blob/main/.github/workflows/update.yml) asks the BLS API for new figures in February and March, which normally takes three calls. The build stops if a state or year is missing, a rate doesn't match its two numbers, or the sectors don't add up. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
