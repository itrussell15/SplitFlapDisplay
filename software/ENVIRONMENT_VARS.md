# Environment Variables

The following environment variables are available for deployment of the app. Depending on your deployment method, you can use different approaches. For docker, you will want to set them when you run your docker run, if you are simply calling the FastAPI directly, you can set them in a .env file and set it as a variable. There is an [example file here](.env.example).

## Environment Variables via FastAPI

You can pass the .env file into your FastAPI call with the `--env-file` flag. So an example call would look like
```
# From the software folder
uvicorn app.main:app --env-file .env.example --host 0.0.0.0 --port 8111 
```

## Variables 

| Name | Description | Example Value |
| :--- | :--- | :---: |
| DISP_MAX_ROWS | Number of rows in your display | 3 |
| DISP_MAX_COLUMNS | Number of columns in your display | 15 |
| DISP_NUM_FLAPS | Number of flaps per module | 64 | 
| DISP_MOTOR_RESOLUTION | Steps per revolution of your motor | 4096 | 
| DISP_USB_PORT | Target USB port(s) for connecting to display (this can be multiple if you have a multi-bus setup, just make sure they are comma separated) | `/dev/ttyUSB0`, `/dev/ttyUSB1` | 
| DISP_APP_PATHS | Comma separated paths with app files | `app/components/display/base_apps` | 
| DISP_DB | Path to your database file | `~/SplitFlapDisplay/split_flap.db` | 
| MOCK_MODE | Create fake hardware to enable testing without being connected to physical display | false | 
| DISP_FAIL_IF_MODULE_GAPS | Throw error if you don't have all the expected modules. There should be 45 in this example otherwise fail on startup | true | 
| OPEN_WEATHER_API_KEY | API Key for the weather app. Can be made [here](https://openweathermap.org/) | test | 
| FINNHUB_API_KEY | API Key for the stock app. Can be made [here](https://finnhub.io/) | test | 