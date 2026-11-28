# Reading local economic activity from satellite night lights

Full transcript of the video.

Can you sense how a local economy is moving before the official statistics come out? Sometimes, yes. The answer is to watch the change in the lights the Earth gives off at night, as a proxy for activity. In this video we look at who uses satellite nighttime light this way, a real Tokyo-area study, where it fits in the workflow, what it can decide, its limits, and why it runs on free data.

## About Satellite to Decision

Satellite to Decision, which makes this video, publishes satellite data market reports and runs two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. The website address and QR code are on screen.

## Where, who, and why

Local economic activity is normally read from official statistics. But statistics take time to compile, and often are not published below the municipal level. In developing regions the statistics themselves can be coarse. So social-science researchers have long used the brightness of the light a satellite sees at night as a stand-in for economic activity. A researcher at ERIA, the Economic Research Institute for ASEAN and East Asia, presented this approach at a JAXA Earth-observation consortium meeting in May 2024. NASA satellite data became public in 2009 and European Space Agency data in 2010, which brought it within reach of social-science budgets.

## The case - Tokyo restaurant orders, 2020

The headline study measured the effect of the shortened-hours orders that local governments gave restaurants during COVID-19. It used NASA's nighttime light product, an about five hundred metre grid, daily, corrected for moonlight, from the second of January to the twenty-third of June 2020. The area was Tokyo and eight neighbouring prefectures. To compare the different local orders, it kept grid cells within one kilometre of the prefecture borders - five thousand and eighty-eight cells, and three hundred forty-two thousand observations. Restaurant locations were counted from OpenStreetMap.

## What the study found

The orders were issued in April 2020; in Tokyo and Kanagawa they ran from the eleventh of April to the eighteenth of June. The result was this - the more restaurants a five hundred metre grid held, the more its night light fell during the order, and significantly so. Grids with no restaurants actually grew brighter, which the paper reads as residents staying home. After the orders were lifted, the light tended to come back. Because the light is available about a week after observation, the paper notes it can signal compliance and economic impact earlier than waiting for accounting records. This is research, not an operational government service.

## Where it fits in the workflow

If a survey team wanted to use this as a reference before statistics arrive, the flow is roughly this. Obtain the free night light data over your area on the five hundred metre grid. Use the quality flags for moon, cloud and snow to choose usable days. Overlay store or business location data, so you can tell commercial from residential from industrial areas. Map the increase or decrease against the previous year or month, as both a map and a time series. Then check the cause of the big changes on the ground and against statistics, and decide where to dig deeper. The preprocessing in step two is the first real hurdle for a public survey team.

## Satellite versus people

The split of roles looks like this. The satellite shows, across the grid, where night brightness rose or fell; it gives a daily series earlier than statistics can; and it fills in where statistics are coarse. The people overlay the store and business location data, confirm the cause of a change on the ground or in the statistics, and judge the policy effect and design the deeper surveys. The satellite finds where something happened. Why it happened, and whether a policy worked, stays a human job.

## Satellite data certifications

A quick note. If you want to turn what you learn into a credential, there are two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. More at the end of the video and in the description.

## What decisions it supports

Here is the data you receive and what it lets you decide. The change map of night light on the five hundred metre grid tells you which areas rose or fell, and where to survey in depth. The time series by area type shows the change around a policy, and gives you a hypothesis to test its effect. The record of usable days and quality tells you how far to trust the indicator, and how to treat cloudy spells. And the cross-check once statistics are out tells you whether to keep using the indicator next year. The night light map is for finding where something happened; cause and policy effect are settled by statistics and field checks.

## Limits as of 2026

The limits matter. First, some land cover is barely lit at night, so farms, mines and similar activity can stay invisible; the report gives the example of large plantations in northern Laos in the early 2000s, before exports began. Second, at five hundred metres a single store cannot be seen - the grid sums the light of its shops, homes, streetlights and roads. Third, light alone does not tell you the cause, and since the satellite observes around eleven at night to midnight, stores that close earlier are hard to catch. Fourth, nitrogen dioxide, another proxy mentioned in the report, is also driven heavily by wildfires, not economic activity alone. Fifth, store locations from open map data are not fully comprehensive.

## What it costs

On cost, the structure is the point. The satellite data is NASA's nighttime light product, free and publicly available, so the data cost is zero. No figure for this research is published. What costs money is the work - the preprocessing, selecting days by quality flags, cutting out the grid, and overlaying - which the report calls the technology hurdle; obtaining and aggregating the store or business location data; and the analysis and the cross-check with statistics, which is mostly staff time. The report lists budget, technology and interest as the three barriers to wider use, and proposes lowering the cost of access and providing data pre-processed for social-science researchers.

## When it fits, and when it does not

Finally, where it fits. It fits when you want a sense of local rise and fall and its timing, in brightly lit commercial or urban areas, comparing the same grid before and after a change, and when you have store or business location data to read it by sector. It does not fit when you need to know whether one specific store or site is open, in areas that are dark at night like farms or mines, when you are comparing brightness between fundamentally different kinds of area, or when you have no way to split the area by sector. When you propose this, three points matter - ask first whether store or business location data exists, never say night light alone tells you the economy, and offer it as an indicator before the statistics, not a replacement for them.

## Considering it for your region?

To consider this for your own region or clients, here is the next step. We help you write the RFP and gather competitive quotes, independent of any satellite operator or analytics company. Use the form in the description to get in touch.

## Two certifications you can earn

One last thing. At Satellite to Decision you can earn two certifications - Satellite Data Analysis Engineer, and Satellite Data Marketer. If you want to turn what you learned into a credential, see the link in the description. Thanks for watching.
