import ollama from "ollama";
import axios from "axios";


let MODEL = "qwen3:4b"; 
let THINK = false;
const SERVER_URL = "http://127.0.0.1:3001";

let messages = [];

export function select_model(model_name) {
    MODEL = model_name;
}

export function toggle_think_mode(mode){
    THINK = mode;
}


export async function callAI(prompt) {

    if (messages.length == 0) {
        let res = await fetch(`${SERVER_URL}/init`)
        let data = await res.json();
        const SYSTEM_INIT_PROMPT = data.response;
        messages.push({ "role": "system", "content": SYSTEM_INIT_PROMPT });
        messages.push({"role":"assistant","content":JSON.stringify({"type":"normal","content":"Hello! I'm your AI assistant helper. I'm ready to help you with any tasks or questions you have."})})
    }


    messages.push({
        role: "user",
        content: prompt
    });

    while (true) {
        const response = await ollama.chat({
            model: MODEL,
            messages: messages,
            stream: false,
            think: THINK,
            format: "json"
        });
       
        const res = response.message.content;

        let res_json;
        let final_content;

        try {
            res_json = JSON.parse(res);
            final_content = res_json.content;
            if (!final_content) {
                throw Error("KeyError,key \"content\" not found")
            }

            messages.push({
                role: "assistant",
                content: res
            });

        } catch (e) {

            messages.push({
                role: "assistant",
                content: res
            });

            messages.push({
                role: "user",
                content: `Error : {${e.message}} ; Maybe there was an error due to malformed JSON response from you. Kindly output perfectly structured JSON only.`
            });

            continue;
        }

        if (res_json.type === "tool_call") {

            const result = await axios.post(
                `${SERVER_URL}/tool_call`,
                final_content
            );

            messages.push({
                role: "user",
                content: `<tool_response>${result.data.response}</tool_response>`
            });

            continue;

        } else {
            return res_json.content;
        }
    }
}

export function reset() {
    messages = messages.slice(0,2);
}