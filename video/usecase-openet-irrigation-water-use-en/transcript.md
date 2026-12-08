# Reporting irrigation water use with satellites instead of meters (OpenET)

Full transcript of the video.

Can farmers report how much irrigation water they used without putting a meter on every intake? In California's Sacramento-San Joaquin Delta, they can. More than seventy percent of farmers there chose to report using satellite estimates instead. In this video, we look at who uses it, where it fits in the workflow, how accurate it is, its limits, and what it costs.

## About Satellite to Decision

Satellite to Decision, which makes this video, publishes satellite data market reports and runs two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. The website address and QR code are on screen.

## Where, who, and why

The setting is the western United States. The main case is the Sacramento-San Joaquin Delta, an inland river delta of about seven hundred fifty thousand acres. The users are water regulators, irrigation districts and farmers. Water rights, allocations, drought restrictions and checks on water savings all depend on knowing who used how much water. In 2023, California began requiring farmers to keep a water meter or measuring device on each diversion. But the Delta has thousands of diversions, so installing and maintaining them is hard and expensive.

## What OpenET is

OpenET is a data platform for evapotranspiration, the water that crops and soil release into the air. In practice, that is the water a crop actually consumed. Landsat satellites measure surface temperature and reflected sunlight. These are combined with weather data in physically based models, for every quarter acre of land. A free web tool, the Data Explorer, shows monthly values for the current year and the past five years. It was built by NASA, the US Geological Survey, the Department of Agriculture, universities, the Environmental Defense Fund and Google Earth Engine, with more than one hundred partners testing it.

## How the Delta uses it

Here is how it works in the Delta. Farmers worked with the Delta Watermaster, the State Water Resources Control Board and the OpenET team to create the Delta Alternative Compliance Plan, or Delta ACP. Each farmer's place of use is mapped. OpenET estimates the water consumed on those fields. Farmers then complete their use reports on the Delta ACP website in a matter of minutes. According to NASA, it is the first time satellite-based evapotranspiration has been automatically integrated with a state-managed water reporting system.

## Results reported

The results, as NASA reported in October 2024. The year before, more than seventy percent of farmers in the Bay-Delta region chose to use OpenET and report through the Delta ACP website. That saved farmers hundreds of hours preparing reports and avoided millions of dollars in meter costs. The Delta Watermaster said there is no viable plan B without OpenET for water use reporting. Note that the millions of dollars are avoided meter costs, not the cost of OpenET itself.

## How accurate is it?

How accurate is it? A 2024 study in Nature Water compared OpenET with measurements at one hundred fifty-two ground stations across the United States, mostly flux towers. On cropland, the six-model average had a mean error of fifteen point eight millimetres per month, about seventeen percent of observed water use, with an r squared of zero point nine. Over shrubland and forest, accuracy was lower. And the best single model depends on the crop and region, so the average of six models performed best overall.

## Limits as of 2026

Now the limits. First, the unit is about a quarter acre, from thirty metre pixels, which is too coarse for small, fragmented plots. Second, the cropland error is around seventeen percent per month, and worse for shrubland, forest and wetlands. Third, the satellites see in optical and thermal light, so clouds block them. OpenET Brazil, launched in March 2024 with Brazil's national water agency, names cloudy growing seasons as a challenge. Fourth, it estimates water consumed, not water diverted, and it cannot tell river water from groundwater. Rain and irrigation are also mixed together. Fifth, it runs for the western US and Brazil. Anywhere else, you have to run and validate the models yourself.

## Plans and training for organisations

A quick note. For organisations we offer in-house training and a corporate plan, so your whole team can use the market reports, use cases and training. See the form in the description.

## Steps to adopt it

If you bring this into a water reporting program, here is a possible sequence. This is a suggested approach, not a published procedure. First, build a table that links fields, intakes and water rights holders, because the satellite cannot tell you where the water came from. Second, compute monthly evapotranspiration per field. Third, check the errors against ground data, and decide which fields are good enough to report. Fourth, write the conversion rules into the program, how consumption becomes a reported number, how rain is removed, and how cloudy months are filled. Fifth, use it for annual reports and allocations, and keep some meters to cross-check.

## What decisions it supports

Here is what you receive and what it lets you decide. Monthly and yearly evapotranspiration per field shows how much water each field consumed and where to target savings. The regional map shows where demand is concentrated, as an input to allocations. A comparison with ground data, which you build yourself, tells you which fields and crops can be reported this way. And records from the intakes that keep meters tell you whether the satellite numbers remain trustworthy.

## The cost picture (estimate)

What does it cost? There is no published price for a program like the Delta's, so this is an outline with assumptions, not a quote. The data is free. The OpenET Data Explorer is a free web tool, and Landsat imagery is free from the US Geological Survey. In the western US the calculation is already done, so the cost goes into mapping fields and designing the rules. Elsewhere, assume the main cost is staff time to run the models and validate them against ground data. Connecting a reporting website to the data is extra development, and its cost is not published. Ongoing costs include yearly checks, filling cloudy months and maintaining the meters you keep.

## When it fits, and when it does not

Finally, where it fits. It fits large fields, cropland, dry regions with clear growing seasons, programs that need water consumed, and places where regulators and farmers can agree on the conversion rules. It does not fit small fields, forest or wetland, cloudy growing seasons, programs that need the diverted volume or the water source, or rules that demand a satellite estimate be treated exactly like a meter. When you propose this, check field sizes and what number the rules require first. Never call it as accurate as a meter. And design the agreement between regulator and farmers before the technology, as the Delta did.

## Considering it for your region?

To consider this for your own region or client, here is the next step. We help you write the RFP and gather competitive quotes, independent of any satellite operator or analytics company. Use the form in the description to get in touch.

## Two certifications you can earn

One last thing. At Satellite to Decision you can earn two certifications - Satellite Data Analysis Engineer, and Satellite Data Marketer. If you want to turn what you learned into a credential, see the link in the description. Thanks for watching.
