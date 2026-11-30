# DECISIONS

## 1. The visit

**I would send the technician to S06 – South Hills Fire Station.**

The main reason is that S06 seems to have a problem with its internal clock. After the battery replacement on March 24, found the duplicate timestamps, a six-hour difference between GPS time and the station's recorded time, and 36 missing readings at the end.
This is more concerning because incorrect timestamps can affect the entire dataset. Even if the weather readings themselves are correct, it might not know exactly when they were recorded.
The technician should first compare the station's clock with the correct GPS time. Before changing anything, they should save the existing data so that nothing important is lost. Then they should check the battery, power connections, clock settings and reboot history.

I would choose S06 over S08 because its problem seems more serious. At S06 the station clock may not be working correctly after the battery replacement. It is recording different weather readings with the same timestamps and GPS time is six hours different from the logger time. This makes it difficult to know when the readings were actually recorded.

S08 also has problems, including missing data for some hours and duplicate records on April 5. However, these issues mainly affect the availability and reliability of its data.

I feel S06 needs attention first because a clock problem can affect the timing of many readings and make the overall data analysis unreliable. Fixing the clock issue could help prevent similar problems in the future. S08 is also important, but I would send the technician there after checking S06.




## 2. Least certain call

I would choose the S06 GPS time mismatch as my least certain decision.
Evidence that supports the flag: The checker found that 439 GPS records have a time difference of six hours compared with the station's logger time. This could mean the station clock or its time settings are incorrect.
Evidence against the flag: The difference might be caused by a time-zone setting or a difference in how the GPS and logger record time. It does not automatically mean that the weather readings themselves are wrong.
What would settle it: I would compare the GPS time and logger time for the same readings on 24 March 2025, and confirm whether both are supposed to use UTC. This would help show whether the six-hour difference is a real clock problem or just a time-setting difference.
I am keeping this flag because the timing issue could affect the analysis, but I would not change the timestamps until it is confirmed.


## 3. Where the AI was wrong

The AI started writing code using hardcoded values instead of making the checker flexible.
The assignment clearly required the checker to work with other data packs in the same format, not just the current weather station data.
I stopped the AI and explained that I did not want hardcoding. I asked it to make the code read the input folder and process the station data dynamically. This made the solution more reusable and suitable for other data packs.

## 4. Next year: 500 stations

I would make the checker faster and able to process all 500 stations automatically. I would also add priority levels to the flags, so the most serious problems appear first. This would help the team focus on the issues that need attention.
I would remove rules that create too many unnecessary warnings. For example, high humidity does not always mean the sensor is faulty. I would also avoid creating repeated flags for the same problem.
I would not allow the system to change weather readings or timestamps on its own. I would also not let it decide whether a sensor needs replacement. These decisions need proper checking and sometimes a technician's visit.



## 5. By hand: solar-noon estimate for S04 on 20 March 2025

I calculated the estimated solar noon for S04 using its longitude, which is 105.146° West.
First, I multiplied the longitude by 4 because the Earth takes about 4 minutes to rotate by 1 degree.
105.146 × 4 = 420.584 minutes, which is about 7 hours.
Since S04 is west of the Prime Meridian, I added these 7 hours to 12:00 UTC. This gave me approximately 19:01 UTC.
Next, I considered the equation of time, which was approximately -8 minutes on 20 March 2025. I added around 8 minutes to the calculated time.
So, my final estimated solar noon was around 19:09 UTC.
I calculated this because I wanted to check whether S04's sunlight readings (ghi_wm2) were recorded at the expected time. Around solar noon, sunlight is generally strongest on a clear day. This estimate can help identify possible timing issues in the data.