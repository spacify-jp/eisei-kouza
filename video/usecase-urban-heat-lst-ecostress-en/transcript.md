# Mapping a city's heat with satellite land surface temperature

Full transcript of the video.

In a heat wave, some districts of a city run far hotter than others. Can you see that difference across a whole city at once, instead of from a handful of weather stations? Thermal satellites can show it. They measure the temperature of the ground surface, district by district. In this video we look at who uses it, where it fits, what it lets you decide, the limits as of 2026, and the cost. One note up front - this measures the temperature of the ground, not the air people feel.

## About Satellite to Decision

Satellite to Decision, which makes this video, publishes satellite data market reports and runs two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. The website address and QR code are on screen.

## Where, who, and why

The buyer here is a city's environment and public-health departments. In a heat wave they have to decide, on a limited budget, which districts get cooling shelters, street trees, greening, or heat-reflective paving first. Traditionally they judged this from a few weather stations and from complaint or ambulance counts. But stations are few, and nothing showed the spread of heat at the district level. A thermal satellite measures the heat coming off the ground and maps surface temperature across the whole city at once, so you can compare districts and pick where to act.

## What ECOSTRESS saw in Delhi

The example comes from NASA. ECOSTRESS - the Ecosystem Spaceborne Thermal Radiometer Experiment on Space Station - is a thermal instrument launched to the International Space Station in 2018. On the night of May 5, 2022, during an Indian heat wave, it captured heat islands near Delhi. This is a research observation that shows what the instrument can do, not a case where a city used it to decide on measures. Nighttime surface temperatures in Delhi and several smaller villages were above 35 degrees Celsius, peaking at about 39. The rural fields nearby had cooled to around 15 degrees - a difference of more than 20 degrees. The image covers about twelve thousand three hundred fifty square kilometres, home to about 28 million people.

## A hypothetical workflow

Here is a hypothetical workflow, not a real procedure. First, pick cloud-free day and night images for the summer you care about; since the observation time varies day to day, choose images taken at similar times. Second, average the surface temperature within each district and map the spread across the city. Third, overlay what the satellite cannot see - the elderly population, ambulance counts, and where cooling shelters are - from the city's own statistics. Fourth, choose the priority districts and the measures. And fifth, confirm on site by measuring air temperature and a heat index, both before and after the measures.

## Satellite versus people

The split of roles looks like this. The satellite maps surface temperature across the whole city at about seventy-metre pixels, shows the spread between districts both day and night, and the data comes free of charge. The people overlay the health statistics and the elderly population, check how the surface temperature relates to air temperature and ambulance counts, and decide which districts to act on and how. The satellite shows you where heat concentrates; it does not choose the measures.

## What decisions it supports

Here is the data and what it lets you decide. The city-wide surface-temperature image, by day and by night, shows the spread of heat and the candidate districts to study. Averaging it by district - which you build yourself in a GIS - gives you a priority order and candidate sites for greening or reflective paving. The quality and cloud-mask information tells you which pixels to drop and which images are usable. And overlaying the elderly population and ambulance counts shows where heat and vulnerability overlap, which guides where to place cooling shelters.

## Satellite data market reports

A quick note. Market size, players and overseas cases by sector are in our satellite data market reports, with sources. See the link in the description.

## Limits as of 2026

The limits, as of 2026. First, it measures the temperature of the ground. At night that is close to the air temperature, but by day the ground runs hotter, and it is not the heat index that reflects how a body feels. Second, at about seventy metres a single pixel cannot separate sun from shade, or a road from a street tree. Third, clouds block it, the observation time shifts from day to day because the station is not in a sun-synchronous orbit, and how often a place is seen depends on the site. Fourth, it cannot tell you where or when heatstroke cases occur, or anything happening indoors - the satellite sees the outdoor ground surface. And it remains a research observation, not a record of a city deciding its measures with it.

## How far do free satellites go?

So how far do free satellites take you? ECOSTRESS data is free from NASA's land-processes archive, and the surface-temperature product is published about a day after each observation. For a steady, fixed observation time over long periods, Landsat 8 and 9 carry a thermal sensor at one hundred metres, on a fixed schedule, free from the US Geological Survey since 2008. The rule of thumb - use ECOSTRESS when you need about seventy metres at different times of day, and Landsat when you need a fixed time compared across years. Either way the data itself costs nothing; the cost is the labour to analyse it and cross-check it.

## What it costs

On cost. The data is free - ECOSTRESS from NASA's archive and Landsat from the US Geological Survey. The main cost is labour - selecting the images, averaging by district, and overlaying the city's statistics. A geographic information system is enough; no new hardware is needed. Then each summer you reselect images, and you keep measuring air temperature on site before and after the measures. NASA built the ECOSTRESS instrument under a thirty-million-dollar cost cap, but that is NASA's development cost, not anything the user pays. No service price for this kind of work is published, so this runs on free data, with the budget going to people and field measurement.

## When it fits, and when it does not

Finally, where it fits. It fits when you want to know which districts are relatively hotter, at the scale of a district or a school zone, comparing clear-day images between day and night, and when you have health statistics and field measurement to back it up. It does not fit when you need the absolute air temperature or heat index, when you need the scale of a single block, road, or building, during cloudy spells or for daily continuous monitoring, or when you would decide from the satellite image alone. Three points when you propose it - confirm the planning unit first, never say the satellite gives you air temperature, and be clear that this is still a research-stage observation.

## Considering it for your city?

To consider this for your own city or client, here is the next step. We help you write the RFP and gather competitive quotes, independent of any satellite operator or analytics company. Use the form in the description to get in touch.

## Two certifications you can earn

One last thing. At Satellite to Decision you can earn two certifications - Satellite Data Analysis Engineer, and Satellite Data Marketer. If you want to turn what you learned into a credential, see the link in the description. Thanks for watching.
