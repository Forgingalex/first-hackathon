# My Fiscal Intelligence Hackathon Journey

I joined the 10Alytics Hackathon about a week ago. It was a two days event focused on fiscal intelligence, and we had about ten hours to solve the challenge. Let me tell you what happened.

<img width="721" height="510" alt="image" src="https://github.com/user-attachments/assets/a504f0c9-0124-42a3-ad4c-3f51d71f92c5" />

## How It Started

The hackathon kicked off with a Zoom call. They introduced the event, explained what it was all about, and we met the judges. Then at 12:00pm, they dropped the case study on us. Our deadline was 9:00pm that same day.

Talk about pressure.

They gave us this massive Excel file filled with fiscal data from African countries. We're talking years of economic indicators like budget deficits, GDP growth, health expenditure, unemployment rates, government debt, all of it. The task was to analyze this data and find meaningful insights, particularly around Nigeria's fiscal health compared to the rest of Africa, and map everything to SDG indicators.

I'll be honest, it was tough. Really tough. I didn't make it to the finals. But I learned so much along the way, and I'm proud of what I built in those ten hours.

## What I Built

Looking back at my code now, I can see the journey I took to solve this problem. Let me walk you through how I approached it.

### Starting With The Data

First things first, I had to make sense of this raw data. It was messy. The indicator names weren't consistent. Some had extra spaces, some were slightly different. I started by cleaning everything up, creating a mapping to standardize all these different indicator names into something I could actually work with.

Then I transformed everything from this long format where each row was a single indicator value, into a wide format where each country and year became a row with all indicators as columns. This pivot was crucial because it let me actually analyze relationships between different economic factors.

I also had to deal with missing values. Some countries had gaps in their data. I used a combination of forward filling, backward filling, and median imputation grouped by country. Not perfect, but it worked for the time I had.

### Creating Better Indicators

Once I had clean data, I realized the raw numbers alone weren't telling me enough. I needed to create some derived indicators that would actually mean something.

So I built things like debt to GDP ratio, budget balance as a percentage of GDP, capital expenditure share of total expenditure, health spending per capita, trade openness, tax effort, and real GDP per capita. These ratios and per capita measures gave me a much clearer picture of fiscal health than just looking at absolute numbers.

### The Visualizations

I created six different visualizations, each telling a different part of the story.

The first one was a comparison of Nigeria against the African average. I wanted to see how we stacked up on key indicators like debt to GDP, budget balance, inflation, and capital expenditure share. The charts showed Nigeria's trajectory over time compared to the continent's average, and honestly, some of the patterns were really interesting.

Then I tried to connect everything to the Sustainable Development Goals. I mapped my indicators to SDG 1 and 2 by looking at real GDP per capita versus unemployment as proxies for poverty and hunger. For SDG 3, I analyzed health expenditure per capita across countries. For SDG 8 and 9, I looked at how capital expenditure related to GDP per capita, thinking about infrastructure and growth.

The fiscal risk heatmap was probably the most visually striking. I created heatmaps showing debt to GDP, inflation, budget balance, and unemployment rates across all countries and years. You could literally see which countries were in trouble and when, just by looking at the colors. It was like a fiscal health dashboard.

### The Machine Learning Part

The last thing I added was anomaly detection using Isolation Forest. I trained it on eight key fiscal features to find country year observations that stood out as unusual. The idea was to flag potential fiscal distress early. The visualization showed normal data points in green, anomalies in red, and Nigeria's path highlighted in blue with a star marker.

This part was challenging because I had to tune the contamination parameter and think about what features actually mattered for fiscal health. But it worked, and it identified some interesting outliers in the data.

## What I Learned

Even though I didn't win, this hackathon taught me a lot. I learned that data storytelling is really about asking the right questions. Each visualization I created was an attempt to answer a specific question about fiscal health.

I also learned that derived indicators are often more valuable than raw data. Creating ratios and per capita measures unlocked insights I wouldn't have seen otherwise.

And honestly, I learned that sometimes just building something complete is an achievement, even if it doesn't win. I went from raw Excel data to a full analysis pipeline with visualizations and a machine learning model in ten hours. That's something.

## Running The Code

If you want to see what I built, you can run it yourself. First, install all the dependencies from the requirements file:

```bash
pip install -r requirements.txt
```

Then navigate to the hack-forge folder and run the analysis:

```bash
cd hack-forge
python fiscal_analysis.py
```

The script will load the data, clean it, create all the derived indicators, generate the six visualizations, and run the anomaly detection. It prints out progress as it goes, so you can see what it's doing.

All six visualization images will be saved in the hack-forge folder when the script finishes running.

## The Files

Here's what's in this repository:

**In the root folder:**
- README.md this file you're reading
- requirements.txt all the Python packages needed
- .gitignore files to exclude from version control
- Alexander Olaiya_presentation.pptx my hackathon presentation slides
- Alexander Olaiya - Hackathon Certificate.pdf my participation certificate

**In the hack-forge folder:**
- fiscal_analysis.py the main script that does everything
- 10Alytics Hackathon- Fiscal Data.xlsx the original data file they gave us
- 1_nigeria_vs_africa_trends.png first visualization
- 2_sdg_1_2_poverty_hunger.png SDG 1 & 2 analysis
- 3_sdg_3_health_expenditure.png SDG 3 analysis
- 4_sdg_8_9_growth_infrastructure.png SDG 8 & 9 analysis
- 5_fiscal_risk_heatmap.png fiscal risk assessment
- 6_anomaly_detection.png machine learning anomaly detection

## Project Structure

```
Alexander_Fiscal_Intelligence_hackathon/
├── README.md
├── requirements.txt
├── .gitignore
├── Alexander Olaiya_presentation.pptx
├── Alexander Olaiya - Hackathon Certificate.pdf
└── hack-forge/
    ├── fiscal_analysis.py
    ├── 10Alytics Hackathon- Fiscal Data.xlsx
    ├── 1_nigeria_vs_africa_trends.png
    ├── 2_sdg_1_2_poverty_hunger.png
    ├── 3_sdg_3_health_expenditure.png
    ├── 4_sdg_8_9_growth_infrastructure.png
    ├── 5_fiscal_risk_heatmap.png
    └── 6_anomaly_detection.png
```

## Final Thoughts

This was my first real hackathon experience, and it pushed me in ways I didn't expect. Ten hours to go from problem to solution taught me about working under pressure, making quick decisions, and focusing on what matters most.

The analysis I built isn't perfect. There are things I would do differently with more time. But it represents a real effort to understand fiscal data and tell a story with it. And sometimes that's enough.

I'm sharing this on GitHub because I want to remember this journey, and maybe it'll help someone else who's working on similar problems. Plus, it's nice to have a record of what I can build when I really push myself.

Thanks for reading.

Alexander Olaiya

