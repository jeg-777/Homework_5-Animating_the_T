# Reflection

## Storm Impact

The animation shows that the storm had a noticeable but not extreme impact on the Orange Line. Around February 23–24, the actual travel time increases slightly compared to the surrounding days. It is not the biggest spike in the month, but you can clearly see that trips were a bit slower than normal.

In the heatmap, the impact is easier to see across specific stops. Around those same dates, there are more darker colors, especially toward the southern end of the line. Stops like Forest Hills, Green Street, and Stony Brook show higher travel times compared to earlier in the month. This suggests delays were more concentrated in those segments.

Service recovery happens fairly quickly. Within a couple of days after February 24, both the daily averages and the stop-level values start to return closer to their normal range.

## Data Limitations

The scheduled_travel_time values are missing for many trips during the storm because MBTA was not running its normal schedule. In our cleaning step, we handled this by dropping rows where scheduled values were missing when computing scheduled totals.

Because of this, the scheduled line in Animation A becomes less reliable during the storm period. There are fewer data points contributing to the average, and in some cases it may not fully represent what service looked like. However, this is still better than filling in fake values, since there was no true schedule being followed during those days.

## Layered Architecture

The separation between acquire, model, and animation layers made development easier. For example, we were able to change how daily averages were computed in the model (like adjusting grouping or handling missing values) without touching the animation code. This saved time and made debugging more focused.

However, there were moments where it felt a bit annoying to jump between files just to trace one issue. For example, if something looked wrong in the animation, we had to check the model layer and sometimes even the cleaning step to understand why.

## AI Usage

I used ChatGPT to help with debugging small issues in the code. It was helpful for explanations and organization, but I had to step in to fix logic errors and make sure everything matched my dataset and assignment requirements. Claude was helpful as well in structuring the layered architecture and providing code segments throughout the layers.
