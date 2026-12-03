import {getFlaps} from './common.js';

let flapValues = null;

async function init()
{

    flapValues = await getFlaps();
    console.log(flapValues);
    console.log("Flaps Page loaded");
}


// Called on Startup
document.addEventListener("DOMContentLoaded", init);