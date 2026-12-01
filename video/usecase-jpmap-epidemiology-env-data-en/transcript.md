# Earth observation data for epidemiology: JAXA's JPMAP platform

Full transcript of the video.

Can a researcher get years of rainfall and temperature for a region without doing any image processing? Yes. The answer is a platform that does the preprocessing for you, so you just pick a place and a period. JAXA built one for public health, called JPMAP. In this video, we look at who uses it, where it fits in epidemiological research, what it lets you decide, how far the free data goes, and what it does not tell you.

## About Satellite to Decision

Satellite to Decision, which makes this video, publishes satellite data market reports and runs two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. The website address and QR code are on screen.

## Who uses it, and why

This case is about research, not a finished service. The users are epidemiologists at universities, public-health research institutes, and international bodies. They want to study how diseases like malaria and dengue, and conditions like heat stroke, relate to rainfall, temperature and vegetation. The problem is that ground observation stations are sparse in many developing regions, and area-wide data going back years is scarcer still. So they turn to satellites, which have observed the whole globe regularly since the 1970s. The catch is that raw satellite data needs image-processing skill to use. JPMAP removes that step.

## How you use it

Here is how it works. You pick a point, a rectangle, or an administrative boundary. For an area, the platform averages the pixels inside it, and you can narrow it by land cover. You choose the period and the interval, daily, half-monthly, or monthly, and the variables you want. Rainfall is summed over the interval; solar, soil moisture, aerosol and surface temperature are averaged; the vegetation index takes the maximum. You get a time-series chart, and a CSV once you register. Then you join that CSV with your own case-count data and decide which variables to put in your model. In short, the satellite side is done for you. The epidemiology is still yours.

## The seven variables

JPMAP provides seven environmental variables. Shortwave radiation, that is incoming sunlight, plus precipitation, soil moisture, a vegetation index called N-D-V-I, aerosol optical thickness, land surface temperature, and elevation. Most come from JAXA's environmental system, drawing on the MODIS sensor aboard NASA's Terra and Aqua satellites. Rainfall comes from JAXA's global precipitation map, hourly, between 60 north and 60 south. Soil moisture comes from the AMSR sensors, with a gap from November 2011 to June 2012 when the instruments were switched. Surface temperature is measured four times a day. Elevation comes from Japan's ALOS satellite.

## What it lets you decide

Here is what you receive and what it lets you decide. The time series of the seven variables tells you which to put in an outbreak-prediction or health-impact model. Each record also carries the number of valid pixels and a standard deviation, so you can see which periods are reliable and where clouds left gaps. You can narrow the average by land cover, to isolate conditions tied to disease-carrying species, such as cropland or wetland. And when you join this with your own case counts, you can study when outbreaks tend to start, and how to time a warning. The published examples are monthly rainfall around Dhaka in Bangladesh from 2010 to 2016, and cropland vegetation around Kisumu in Kenya.

## Limits as of 2026

Now the limits, and these matter. First, the grid is 5 to 25 kilometres, so it cannot see the scale of a single household or village; county level or larger is realistic. Second, surface temperature, the vegetation index and aerosol all come from optical sensors, so cloud cover blocks them, and since epidemiological data is often daily, how often usable data actually exists is a real question. Third, the archive described in the 2019 paper runs from 2002 to 2016; for more recent years you have to check whether it has been updated, or prepare the data yourself. Fourth, and this is easy to get wrong, the satellite measures aerosol optical thickness and surface temperature, not ground-level PM2.5 or air temperature. Those are different quantities. And the satellite cannot tell you when or where patients fell ill; you still collect case data separately.

## Satellite data certifications

A quick note. If you want to turn what you learn into a credential, there are two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. More at the end of the video and in the description.

## Free data, but a research stage

So what does it cost, and how far has it gone? The underlying satellite data from agencies like JAXA, NASA and ESA is free, and the paper lists no usage fee for the platform; you register to download the CSV. But be careful about the stage. JAXA's own 2022 review found that public-health research using satellites is accumulating, with malaria the most studied disease, yet turning it into field risk assessment and response needs more research, and partnerships between researchers, governments, hospitals and international bodies. The early-warning system this platform was meant to support was, at the time of the paper, a future plan. So describe it honestly, as preprocessing for research.

## Where the cost actually sits

Because the data is free, the cost sits somewhere different from most satellite cases. This is a structure, not a quote. Assume the satellite data is zero cost, with no image-processing contract, because JPMAP does that step. The real cost is people, the epidemiologists and statisticians, and the work of collecting and anonymising patient data, which carries ethics and privacy obligations. Extra cost comes only if you need years after 2016, or variables JPMAP does not carry, such as cloud fraction or leaf area index, which you would then process yourself. The platform's development budget is not public, and the paper lists no funding source.

## When it fits, and when it does not

Finally, where it fits. It fits developing regions where ground data is sparse, and analyses that reach back in time. It fits county or province units, above the 5 to 25 kilometre grid, and monthly or seasonal questions, for example, does the rainy season lead the outbreak season. It does not fit dense urban monitoring networks, the scale of a village or a single address, daily data with no gaps, or cases where you need PM2.5 or air temperature itself. When you advise on this, three things matter. Check the unit and period of the case data first. Never say the satellite gives you PM2.5 or air temperature; call it a proxy. And state the research stage plainly.

## Planning an epidemiological study with satellite data?

To plan a study like this, here is the next step. We help you write the RFP and gather competitive quotes, independent of any satellite operator or analytics provider. Use the form in the description to get in touch.

## Two certifications you can earn

One last thing. At Satellite to Decision you can earn two certifications - Satellite Data Analysis Engineer, and Satellite Data Marketer. If you want to turn what you learned into a credential, see the link in the description. Thanks for watching.
