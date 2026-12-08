# Satellite data for PM2.5 exposure where ground monitors are sparse

Full transcript of the video.

How do you estimate long-term air pollution exposure in places that have no ground monitors? You can turn to satellites. A research group at Washington University in St. Louis publishes a free global dataset of fine-particle, or PM2.5, concentrations estimated from satellite data, covering 1998 to 2024. In this video, we look at who uses it, where it fits in a health study, what decisions it supports, how far the free data goes, and what it does not tell you.

## About Satellite to Decision

Satellite to Decision, which makes this video, publishes satellite data market reports and runs two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. The website address and QR code are on screen.

## Who uses it, and why

Let us start with who and why. The users are epidemiologists, public-health research institutes, and international agencies. They want to link how much air pollution people have breathed over years to the chronic diseases they develop. But here is the problem - ground monitors cluster in cities, they are scarce in developing countries, and records going back twenty years are thinner still. So for people in places with no monitor, there was simply no concentration to assign. That is the gap this dataset fills.

## Where it fits in a health study

Here is where it fits in a study. First, you decide which people and which period you need exposure for - one year, or ten. Then you download the global grid, which is free, as an annual or monthly average. You assign a concentration to each person's address, or to their region. You join that exposure with the health records and run the statistics, adjusting for things like age and income. And finally, where a ground monitor exists nearby, you compare against it and write the difference into your study as a limit. Notice that the satellite does not run the study. It supplies one input - the exposure.

## The satellite and the people

The split of roles looks like this, and one point matters more than any other. The satellite does not measure the concentration at the ground. It measures the haze of the whole air column, a quantity called aerosol optical depth. The dataset provider converts that into a ground concentration with a chemical transport model, and then calibrates it to the world's ground monitors using a neural network. That is what you download - the latest global version, covering 1998 to 2024, on a grid of about one kilometre and a coarser one, as annual and monthly averages, free under a Creative Commons licence. Your job is everything on the right - assigning the values, running the statistics, and stating the limits honestly.

## What decisions it supports

Here is what you receive and what it lets you decide. The global grid gives you long-term exposure by region, including places with no monitor. The provider also distributes ready-made tables of population-weighted annual averages by country and region, which let you compare places and roughly count how many people are exposed. Your own join of exposure and health records is what reveals the link between pollution and disease, and where to focus. And the comparison with monitors tells you how large the error is, which belongs in your study as a limit. Remember - the satellite estimate is a stand-in for exposure. The interpretation, and any decision, still needs the epidemiology and the public-health judgment.

## Help with RFPs and competitive quotes

A quick note. If you are considering satellite data, we help you write the request for proposal and gather competitive quotes, independent of any satellite operator or analytics company. See the form in the description.

## Limits as of 2026

Now the limits, as of 2026. First, as we said, the satellite measures the haze of the air column, not the concentration at the ground, so a model has to convert it, and that conversion carries error. Second, even a one-kilometre grid cannot show fine differences - the provider itself notes it cannot fully resolve the detail, so a main road and the street one block back look the same. Third, the data is annual and monthly only. There are no daily values, so a few days of heavy pollution are out of scope. Fourth, the global version publishes no uncertainty figure - only the North America version does. And fifth, it does not give you a person's individual exposure, nor the particle components like black carbon or dust. Those you gather separately.

## How to think about cost

Here is how to think about cost, and this is the article's reasoning with an assumption, not a quote - no price is published for a study like this. The data itself is free, under a Creative Commons licence, and the measurements come from NASA sensors, so you buy no imagery at all. That means the cost is staff time - collecting and anonymising the health records, assigning a concentration to each address, and running the statistics. On the systems side, you need a statistics environment and a mapping tool to overlay the grid on addresses, and because the global high-resolution grid is large, you cut out just the area you need. For a study of, say, ten years of annual averages across one country's municipalities joined to mortality records, the cost is mostly the time of epidemiology and statistics staff. It does not come from buying satellite data.

## When it fits, and when it does not

Finally, where it fits. It fits where monitors are few and you need to go back in time, at the scale of a municipality, a province, or a country, looking at long-term exposure over years and its link to chronic disease. It does not fit where a city already has dense monitors, where you need the roadside or the individual address, where you care about a single bad day, or where you need the particle components. When you propose this, three points matter - first ask about the address precision and the exposure period you actually need, never say the satellite measured PM2.5 directly, and record which version and licence you used.

## Considering it for a study or client?

To consider this for a study or a client, here is the next step. We help you write the RFP and gather competitive quotes, independent of any satellite operator or analytics company. Use the form in the description to get in touch.

## Two certifications you can earn

One last thing. At Satellite to Decision you can earn two certifications - Satellite Data Analysis Engineer, and Satellite Data Marketer. If you want to turn what you learned into a credential, see the link in the description. Thanks for watching.
