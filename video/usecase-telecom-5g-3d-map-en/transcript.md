# Satellite data for 5G network planning: buying a 3D city map

Full transcript of the video.

Before a 5G base station is built, engineers calculate how far its signal will reach. That calculation needs a 3D map of the buildings and trees in the way. One way to get that map, anywhere in the world, is to build it from satellite imagery. In this video, we look at who uses it, where it fits in the design workflow, what it lets you decide, what the published examples cost, and its limits as of 2026.

## About Satellite to Decision

Satellite to Decision, which makes this video, publishes satellite data market reports and runs two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. The website address and QR code are on screen.

## Where, who, and why

The users are telecom carriers and the companies that design radio networks for them. Their job is to work out, before building a base station, how far its signal will reach. This is radio propagation simulation, and it needs a 3D map with the heights and positions of buildings and trees. Three G and four G used 3D maps too, but 5G uses higher frequency bands for its large capacity, so buildings and trees block and weaken the signal more. That calls for a map that describes the shapes of structures and the kinds of trees in more detail.

## Where it fits in the workflow

Here is where it fits. First, decide the target area and the frequency band, and confirm how precise the design must be, which depends on the cell size. Second, if a prepared map already covers the area, buy it by specifying the area; if not, order a new one, in the format your software reads. Third, load it into the propagation software and compare the coverage for each candidate position and direction. Fourth, measure the real received signal on site, and check the causes where it differs from the calculation, such as a new building, a signboard, or a wall material. Finally, decide the position and direction of each base station, and prepare the documents for the licence application. The map does not finish the design. It is the material the calculation and the field work build on.

## What the satellite does, and what people do

The split of roles looks like this. The satellite imagery and the analysis give the shape and height of buildings, trees and bridges across the whole area, with the terrain and land use prepared on one consistent basis, and they can do it the same way anywhere in the world, even where no map exists. The people load that map into the propagation software, compare the candidate sites and directions, measure the real signal on site to check the calculation, and look for the things the map cannot show, like a signboard or a window. The product that started this, AW3D Telecom for 5G, was launched by NTT DATA with RESTEC on the twenty-first of February, twenty nineteen.

## What decisions it supports

Here is what you receive and what it lets you decide. The 3D shapes of buildings, trees and bridges tell you where structures block the signal, so you can compare candidate sites. The land-use classification map lets you set the attenuation for each kind of area. The building-height and ground-height maps support line-of-sight analysis and fixed wireless paths. And the propagation result, which you compute from all of this, is what tells you how many base stations to place, where, and facing which way, and where to measure on site. What the map decides directly is only where the signal is likely to be blocked. The number and position of stations come after the calculation and the field measurement.

## Limits as of 2026

Now the limits, and some of these are our own reading, not statements in the source. First, the accuracy is two metres horizontally and one to two metres in height. That is enough for a cell covering hundreds of metres, but for a millimetre-wave small cell, which travels in straight lines and is easily blocked, that margin can affect the calculation. The source does not say this; it is general reasoning. Second, the map holds the shape and height of buildings, trees and bridges, but not signboards, windows, or wall materials, which matter at high frequencies, so a step of checking against on-site measurement remains. Third, because the map is built from imagery, buildings put up after the imagery are not in it, and the update interval is not disclosed, so in a redevelopment area you must check when the imagery was taken. Fourth, trees are included as shapes, but the seasonal change as leaves come and go is not. And finally, the published benefits are described only in qualitative terms in the provider's own materials, with no third-party figures for how much work was saved. The provider's materials also cite a voice from the UK carrier Vodafone, but we have not confirmed that from a primary source.

## Plans and training for organisations

A quick note. For organisations we offer in-house training and a corporate plan, so your whole team can use the market reports, use cases and training. See the form in the description.

## How far do free satellites go?

So how far can free satellites take you here? The free global elevation data is a ninety metre and thirty metre grid, from an observation made in the year two thousand. It shows the shape of the terrain, the rise and fall of the land. What it cannot give is the height of each individual building, which is exactly what 5G base-station siting in a city needs. So unlike some other use cases, free data does not stand on its own here. For urban 5G design, the premise is a paid 3D map, or a municipal or aerial-survey map.

## What it costs (published examples)

Here are the costs. Unlike many use cases, these are published prices, not an assumption. The provider's domestic material gives two case figures. One, a local 5G licence application, used prepared archive data for twenty-five square kilometres, delivered in seven days, at five hundred fifty thousand yen, about three thousand seven hundred US dollars. Two, an IoT factory, where rooftop detail was built new on request, for thirty square kilometres, delivered in one month, at one point two million yen, about eight thousand dollars. The dollar figures are an assumption at a hundred fifty yen to the dollar. On top of the map come the propagation software, the designer's time, and the field measurement. The minimum order is twenty-five square kilometres, and there is no public price list. These figures are from material dated around twenty twenty-one, so always confirm with a real quote.

## When it fits, and when it does not

Finally, where it fits. It fits an area with no existing maps, such as overseas or a wide suburb, where a cell covers hundreds of metres, where you can use prepared archive data for a short-term job, and where two metres horizontal and one to two metres in height is accurate enough. It does not fit a city centre that already has a precise municipal 3D map, a blockage-sensitive millimetre-wave small cell, a redevelopment area where buildings are changing, or a case where you need windows and wall materials. When you propose this, three points matter. Ask about the frequency band and cell size first, because that decides whether this accuracy is enough. Never say the satellite map removes the need for field checks. And confirm whether the area is already prepared, and when the imagery was taken, since a new build costs more and takes longer.

## Considering it for your network?

To consider this for your own network, here is the next step. We help you write the RFP and gather competitive quotes, independent of any satellite operator or analytics company. Use the form in the description to get in touch.

## Two certifications you can earn

One last thing. At Satellite to Decision you can earn two certifications - Satellite Data Analysis Engineer, and Satellite Data Marketer. If you want to turn what you learned into a credential, see the link in the description. Thanks for watching.
