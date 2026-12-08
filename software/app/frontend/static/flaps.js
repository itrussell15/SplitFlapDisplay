import {getFlaps} from './common.js';

let flapValues = null;

async function init()
{

    flapValues = await getFlaps();
    console.log(flapValues);
    console.log("Flaps Page loaded");
    await loadFlapData();
}

async function loadFlapData(){
    console.log("Loading flap data");

    const flapRes = await fetch("/api/v1/flaps/");
    console.log(`Response: ${flapRes}`);
    const flapData = await flapRes.json();
    const flapValues = Object.values(flapData.flaps || {});
    
    const container = document.querySelector(".flap-container");
    if (!container){
        console.warn("No flap container found to place sections into");
    }

    flapValues.forEach((flap) => {
        const section = buildFlapSection(flap);
        container.appendChild(section);
    });
} 

function buildFlapSection(flap_object) {
    const section = document.createElement("div");
    section.className = "section-card section-card-flap";
    section.dataset.position = flap_object.position;
    
    const positionData = createFlapData("position", flap_object.position);
    const keyData = createFlapData("key", flap_object.key);
    const glpyhData = createFlapData("glyph", flap_object.glyph);
    const colorData = createFlapData("color", flap_object.color_hex);

    section.appendChild(positionData);
    section.appendChild(keyData);
    section.appendChild(glpyhData);
    section.appendChild(colorData);

    const buttonContainer = document.createElement("div");
    buttonContainer.className = "flap-button-container";
    const saveButton = document.createElement("button");
    saveButton.className = "btn btn btn-secondary btn-save"
    saveButton.textContent = "SAVE";
    saveButton.addEventListener("click",  () => updateFlapInformation(section));

    const aliasButton = document.createElement("button");
    aliasButton.className = "btn btn-secondary"
    aliasButton.textContent = "ALIASES";
    aliasButton.addEventListener("click",  () => flapAlias(section));

    buttonContainer.appendChild(saveButton);
    buttonContainer.appendChild(aliasButton);

    section.appendChild(buttonContainer);

    return section;
}

function createFlapData(data_type, data_value){
    const card = document.createElement("div");
    card.className = "flap-data";
    card.id = data_type;

    const header = document.createElement("div");
    header.id = "header";
    header.textContent = data_type != "glyph" ? data_type.toUpperCase(): "DISPLAYED VALUE";

    const body = document.createElement("div");
    body.id = "body";
    
    if (data_type != "position")
    {
        const inputField = document.createElement("input");
        if (data_type == "color"){
            inputField.type = "color";
        }
        inputField.value = data_value;
        inputField.id = "flap-input-value";
        inputField.name = data_type;
        body.appendChild(inputField);

    }
    else {
        body.textContent = data_value;
    }

    card.appendChild(header);
    card.appendChild(body);

    return card;
}

function flapAlias(section) {
    const position = section.dataset.position;

    const aliasRequest = fetch(
        `/api/v1/flaps/position/${position}`
    ).then(
        async (res) => {
            const data = await res.json();
            if (!res.ok) {
                showToast(data.detail || `Update failed (HTTP ${res.status})`, "error");
                return;
            }
            fillAliasesPopup(position, data.aliases);
        }
    );

    const addButton = document.getElementById("new-alias-button");
    addButton.onclick = () => addFlapAlias(position);
    window.openPopup("flap-alias-popup");
}

function fillAliasesPopup(position, alias_data){
    const content = document.getElementById("flap-alias-popup-content");
    content.replaceChildren();

    if (alias_data.length === 0)
    {
        content.textContent = `No aliases found for position ${position}.`;
        return;
    }

    alias_data.forEach(item => {
        console.log(`Create section for ${item}`);
        const section = document.createElement("div");
        section.className = "section-card section-card-alias alias-section-card";

        const label = document.createElement("span");
        label.className = "alias-section-label";
        label.textContent = item;

        const deleteButton = document.createElement("button");
        deleteButton.type = "button";
        deleteButton.className = "alias-section-delete";
        deleteButton.setAttribute("aria-label", `Delete alias ${item}`);

        const icon = document.createElement("i");
        icon.className = "fa-regular fa-trash-can";
        icon.setAttribute("aria-hidden", "true");
        deleteButton.appendChild(icon);

        deleteButton.addEventListener("click", (event) => {
            event.preventDefault();
            event.stopPropagation();
            removeFlapAlias(position, item);
        });

        section.appendChild(label);
        section.appendChild(deleteButton);
        content.appendChild(section);
    });

}

function addFlapAlias(position) {
    console.log(`Adding flap alias for ${position}`);
    const aliasInput = document.getElementById("flap-alias-input");

    const addRequest = fetch(
        `/api/v1/flaps/alias`, {
        headers: { "Content-Type": "application/json" },
        method: "POST",
        body: JSON.stringify({
            position: Number(position),
            alias: aliasInput.value
        }),
    }).then(
        async (res) => {
            const data = await res.json();
            if (!res.ok) {
                showToast(data.detail || `Update failed (HTTP ${res.status})`, "error");
                return;
            }
            fillAliasesPopup(position, data.aliases);
            showToast(`Added alias ${aliasInput.value.toUpperCase()} to position ${position}`);
            aliasInput.value = "";
        }
    );
}

async function removeFlapAlias(position, alias) {
    try {
        const response = await fetch("/api/v1/flaps/alias", {
            method: "DELETE",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ position: Number(position), alias }),
        });
        const data = await response.json();

        if (!response.ok) {
            showToast(data.detail || `Could not delete alias ${alias}`, "error");
            return;
        }

        showToast(`Deleted alias ${alias}`);
        fillAliasesPopup(position, data.aliases ?? []);
    } catch (error) {
        console.error("Failed to delete flap alias:", error);
        showToast("Connection error", "error");
    }
}

function updateFlapInformation(section) {
    console.log(`Position ${section.dataset.position} requested an update`);

    const key = section.querySelector('[name="key"]')?.value;
    const glyph = section.querySelector('[name="glyph"]')?.value;
    const color_hex = section.querySelector('[name="color"]')?.value;

    fetch("/api/v1/flaps/", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            position: Number(section.dataset.position),
            key,
            glyph,
            color_hex,
        }),
    })
    .then(async (res) => {
        const data = await res.json();
        if (!res.ok) {
            showToast(data.detail || `Update failed (HTTP ${res.status})`, "error");
            return;
        }

        showToast(`Flap at position ${section.dataset.position} updated`);
    })
    .catch(() => {
        showToast("Connection error", "error");
    });
}




// Called on Startup
document.addEventListener("DOMContentLoaded", init);