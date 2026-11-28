# SAR satellites map offshore wind resource around Ireland (free data)

Full transcript of the video.

Can you compare the wind resource across candidate sea areas before you place a single buoy? Yes. The answer is to map the sea-surface wind first, from free radar satellite data. A university team in Ireland did this for the whole coast and checked it against weather buoys. In this video, we look at who uses it, where it fits in site selection, what decisions it supports, how accurate it is, and where its limits are.

## About Satellite to Decision

Satellite to Decision, which makes this video, publishes satellite data market reports and runs two certifications - Satellite Data Marketer, and Satellite Data Analysis Engineer. The website address and QR code are on screen.

## Where, who, and why

The case is set around Ireland, in a study by the marine energy research centre at University College Cork, published in Wind Energy Science in 2020. The users in mind are offshore wind developers and energy authorities. The goal is to rank candidate sea areas by wind strength before deciding where to place observation instruments. The problem is that buoys and coastal stations measure only single points, they cannot cover a whole sea area, and putting instruments offshore takes time and money. So the satellite is used to compare the wind across areas as a map.

## Where it fits in the workflow

Here is where it fits. It goes in at the very start of site selection, before instruments are placed. First, collect two or more years of the satellite sea-surface wind product for the candidate areas. Second, compare it against existing buoys and coastal stations to measure how far off it is. Third, fit a statistical distribution and build one-kilometre maps of mean wind speed and mean wind power density. Fourth, compare the areas, and decide where to place lidar or buoys and which areas to drop. Finally, start field observation, which is what actually assesses hub-height wind and bankability. The satellite narrows the choices; it does not replace the field campaign.

## How the satellite reads the wind

Here is how it works. Synthetic aperture radar, or SAR, records the roughness of the sea surface as the strength of the returned echo. The stronger the wind, the rougher the sea, so the wind speed near the surface can be worked back from the echo. The European Space Agency publishes this as the Sentinel-1 Level-2 ocean wind product, giving the wind at ten metres above the sea on a one-kilometre grid. Unlike older scatterometers at about twelve kilometres, this grid reaches close to the coast, and radar is not blocked by cloud or darkness.

## The validation around Ireland

Here is what the validation found. Over two years, from May 2017 to May 2019, the team collected five thousand five hundred and nine Sentinel-1 images. They compared them against four offshore weather buoys and three coastal stations, giving one thousand five hundred and forty-four matched pairs at the same times. On these pairs, the satellite wind reads low, by about zero point four metres per second against both. The root-mean-square error is around one point four to one point five metres per second, and the correlation is zero point nine three and zero point nine two. The bias is larger in light winds, because a calm sea stays smooth and the radar has little to read.

## Why it still works for wind resource

So why does a biased reading still give a useful wind resource? Because the resource is a long-term average, not a single reading. When two years of data are fitted with a Weibull distribution, the speed bias cancels out. The mean wind power density then comes within about ten percent at the buoys and about five percent at the coastal stations. Since power scales with the cube of the wind speed, small speed errors could have grown large, so the authors call this result notable. They also checked the effect of the satellite only passing in the fixed morning and evening windows, and found it changed the mean power by less than seven percent. The northwest sea area, above fifty-three degrees north, stood out at around seven hundred watts per square metre, about twenty percent above the roughly five hundred elsewhere.

## Satellite data market reports

A quick note. Market size, players and overseas cases by sector are in our satellite data market reports, with sources. See the link in the description.

## What decisions it supports

Here is the data you receive and what it lets you decide. The mean wind speed map, on a one-kilometre grid, tells you which sea areas to compare and which to drop. The seasonal power density map tells you where to place lidar or buoys, and how the wind shifts by season. The map of how many samples fell in each grid cell tells you which values to trust and how large the daily-cycle bias may be. And the comparison table against existing observations tells you how much to correct the data, and whether you can use absolute values or only a relative ranking. The field observation that follows is what gives you bankable numbers for finance and tenders.

## Limits as of 2026

The limits are stated plainly in the study. First, the satellite passes only in fixed morning and evening windows, ten to twenty times a month, so it cannot capture how the wind changes through the day. Second, the output is the wind at ten metres, not at the turbine hub height of around one hundred metres, which needs a separate conversion the study does not cover. Third, the wind reads about zero point four metres per second low, and worse in light winds, so you cannot use it uncorrected. Fourth, within one kilometre of shore and at the edge of the radar swath the data is unreliable, and faint stripes from the satellite's orbit remain in the averaged maps. Wind shear, turbulence, and the temperature layering of the air cannot be seen from the surface wind at all; those come from offshore lidar or buoys.

## How far does free data go?

So how far does free data take you? In this case, all the way through the mapping. The entire study runs on free Sentinel-1 ocean wind data, under the Copernicus licence, which also allows commercial use. The one-kilometre maps and the whole validation were built without buying any imagery. What you still pay for is the analysis labour, collecting two years of the product, screening it, running the statistics and the mapping, and then the field campaign of lidar or buoys, which remains necessary for hub-height wind and bankability. One caution, though. This worked because Ireland had buoys and stations to check against. Without comparable records near your area, you cannot measure the bias, and you are limited to a relative ranking of the areas rather than absolute values.

## When it fits, and when it does not

Finally, where it fits. It fits at the early stage of site selection, before instruments go in; where the sea area is at least one kilometre from shore and clear of the swath edge; where you have comparable buoys or stations to check against; and where what you need is the mean wind speed and power at ten metres. It does not fit as a basis for bankability, finance, or a tender; within one kilometre of shore or along a complex coastline; where you have no reference records but need absolute values; or where you need the wind at hub height, the turbulence, or the daily cycle. When you propose this, three points matter. Ask first whether comparable observation records exist. Never say the satellite gives you the wind resource outright, because it is a ten-metre wind that reads low. And explain the orbit stripes and the unreliable edges up front, because a clean-looking map hides that the accuracy varies by place.

## Considering it for your region?

To consider this for your own region or client, here is the next step. We help you write the RFP and gather competitive quotes, independent of any satellite operator or analytics company. Use the form in the description to get in touch.

## Two certifications you can earn

One last thing. At Satellite to Decision you can earn two certifications - Satellite Data Analysis Engineer, and Satellite Data Marketer. If you want to turn what you learned into a credential, see the link in the description. Thanks for watching.
