# Satellite data maps 86,000 solar farms and 375,000 wind turbines

Full transcript of the video.

Can you track every large solar farm and wind turbine on Earth, and see when each one was built? Largely, yes. The answer is to detect them from satellite imagery, quarter after quarter. A research team at Microsoft, Planet, and The Nature Conservancy did exactly this and released the data for free. In this video, we look at who uses it, where it fits, what it lets you decide, how far it goes, and what it costs.

## About Satellite to Decision

Satellite to Decision, which makes this video, publishes satellite data market reports and runs two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. The website address and QR code are on screen.

## Where, who, and why

The work is global. It comes from researchers at Microsoft's AI for Good lab, Planet Labs, and The Nature Conservancy. The audience is energy policymakers, investors, and conservation groups. The problem they tackle is this. Official statistics on where and when renewable plants are built arrive slowly, with gaps that differ country by country, and maps of their locations go stale fast. So they used satellites to build a consistent, repeatable picture.

## How the dataset was built

Here is how it was built. They start from Planet's PlanetScope quarterly mosaic imagery, about four point seven metres per pixel. They run deep-learning models across more than thirteen trillion pixels, covering the whole world. Solar farms are detected as shapes, and wind turbines as points. For each site, they estimate the quarter it first appears, which they take as the build date, and the land cover it replaced. The series runs from the fourth quarter of 2017 to the second quarter of 2024.

## The satellite versus the analyst

The division of work looks like this. The satellite and the models detect large solar and onshore wind sites, and estimate each one's build quarter and the land it replaced. The people fill in rooftop solar and offshore wind from other sources, check the counts against official statistics, and make the judgments about land conflicts and planning. The satellite gives the map. The decisions stay with people.

## How well does it match official figures?

So how well does it hold up? By the second quarter of 2024, the dataset holds eighty-six thousand four hundred and ten solar sites, and three hundred seventy-five thousand one hundred and ninety-seven onshore wind turbines. Rolled up to the country level and compared with IRENA's 2023 capacity figures, the match is close. The r-squared is zero point nine six for solar and zero point nine three for onshore wind. That is higher than other open sources. But note what this is. It is a strong match on totals by country, not proof that every single site is captured.

## Limits as of 2026

Now the limits, stated plainly by the authors. First, solar covers only sites larger than ten thousand square metres, so rooftop solar is left out. Second, wind is onshore only, and small turbines under a forty-seven metre rotor are excluded. Third, per-site recall against a validation set is about nineteen point six percent, so many individual sites are missed, even though country totals match well. Fourth, capacity is a rough conversion from area and turbine count, which is why the global solar total comes out five hundred seventy-four point five gigawatts lower than IRENA. And the land each site replaced is estimated from a 2018 map at three hundred metres.

## Satellite data market reports

A quick note. Market size, players and overseas cases by sector are in our satellite data market reports, with sources. See the link in the description.

## What satellites cannot tell you here

There are things the image simply cannot show. It cannot tell you who owns a site, or whether it is wired into the grid. It cannot tell you how much power a site actually generates, or whether it is even running. If old turbines are swapped for more powerful ones on the same spot, the picture barely changes, so that capacity gain is invisible. And rooftop solar and offshore wind are out of scope, so for a full deployment figure you still need separate statistics. The authors are clear that this complements official counts, it does not replace them.

## How a consultant would use it

If you were doing this for a client, here is the flow. Download the open dataset and cut out the country or region you care about. Count sites and area by build quarter to see how fast deployment is growing, and where. Use the 'land replaced' field to flag sites built on farmland or natural land, for conflict analysis. Compare with IRENA or national statistics, and where the gap is large, work out whether it is rooftop solar, offshore wind, or just slow official reporting. Then fill those in from other data, and in the report, keep 'what the satellite saw' separate from 'the full picture'.

## What it costs

On cost, the good news is that the finished dataset is free, under an MIT licence, and you can read it in Google Earth Engine. The source PlanetScope imagery behind it is commercial, and its price is not public. The research cost is not published either. If you only use the open data, there is almost no analysis cost, just the GIS work to cut and count. But if you wanted to rebuild it for a newer quarter yourself, that is a different scale. Related global mapping work used around five hundred fifty terabytes of imagery, a million CPU hours, and twenty thousand GPU hours. For most teams, the point is to use what is already public.

## When it fits, and when it does not

Finally, where it fits. It fits when your target is large solar and onshore wind, when the question is about growth and where sites are clustering, and when you compare at the country or regional scale. It fits when you have a way to cross-check against official statistics. It does not fit if you need rooftop or offshore, if you need exact capacity or actual generation, if you must confirm one specific site given the low per-site recall, or if you plan to settle deployment totals from this data alone. When you propose it, say 'large sites, matched to country totals' - never 'a complete ledger of every installation'.

## Tracking renewables in a market you cover?

To use this for your own market or client, here is the next step. We help you write the RFP and gather competitive quotes, independent of any satellite operator or analytics company. Use the form in the description to get in touch.

## Two certifications you can earn

One last thing. At Satellite to Decision you can earn two certifications - Satellite Data Analysis Engineer, and Satellite Data Marketer. If you want to turn what you learned into a credential, see the link in the description. Thanks for watching.
