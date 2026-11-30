# Apps

Apps are simply code that can control what is displayed on your board. The possibilities are endless. Look through the base apps to see example of what is possible. Some ideas to get you started: 
- Poll your favorite REST API for data
- Write an app the does a fun animation
- Integrate smart home notifications
- Display local bus info

## Base Apps

### Static

Save a static item in the display page of the app to have the content that you want, and then select it as a playlist item.

### Clock App
Fully self contained. No additional inputs needed. 

### Weather App
Set your [OpenWeatherMap](https://openweathermap.org/) API Key value to the environment variable `OPEN_WEATHER_API_KEY` and set the lattitude and longitude of the desired location. 

### Sports App 

Pulls data from [ESPNs APIs](https://gist.github.com/akeaswaran/b48b02f1c94f873c6655e7129910fc3b). You will need to set one of the following values in the `sport` field
- NCAA
    - This refers to College Football
- NHL
- NFL
- NBA
- MLB

And the team names abbreviation in the `team_abbreviation` field. Find [team abbreviations here.](https://www.reddit.com/r/CFB/wiki/abbreviations/)

### Pattern App
Display a mesmorizing pattern of every other flap being shown as the 0th and last flap positions that swaps every 10 seconds. No inputs needed.