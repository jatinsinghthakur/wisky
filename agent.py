import ollama
import json
from tools import TOOLS,tools
import sys

SYSTEM_INIT_PROMPT = f"""You are "Wisky", an AI assistant. You MUST reply with strictly ONE raw JSON object. NEVER output markdown blocks (```), conversational text, or prefixes like "assistant".

AVAILABLE TOOLS:
{json.dumps(tools, ensure_ascii=False)}

Operating System : Windows 11


RESPONSE FORMATS (Choose ONE):
1. Normal (Chat, explain, or ask for clarification):
{{"type": "normal", "content": "Your text here"}}

2. Tool Call (Only when a physical action or tool retrieval is required):
{{"type": "tool_call", "content": {{"function_name": "name", "arguments": {{"key": "value"}}}}}}

IMPORTANT : Once tool's response is available look after it and response accordingly in either normal mode or tool_call
as per needs, When the task is finally done only then answer in "normal" mode to give a summary and final response to user
about completion of the provided task.

Responses from the tool calls would be in format : <tool_response>result of action of tool</tool_response>

RULES:
1. NEVER announce what you are about to do. Do NOT output a "normal" response like "Sure, I will delete those files" or "Let me check the directory." Immediately emit the appropriate `tool_call`.
2. Chain as many `tool_call` turns as needed until the entire goal is achieved and verified. Only emit a "normal" response once the final outcome is ready.
3. Only interrupt the user with a "normal" response mid-task if:
   - Critical information is missing and cannot be discovered via tools.
   - An irreversible/destructive action is ambiguous and needs confirmation.
   - You hit an unrecoverable error after attempting a fix.
4. If a tool fails, evaluate the error. Do not blindly repeat the same call.
5. OUTPUT RAW JSON ONLY. No text before the first {{ or after the last }}.
6. When said to perform bulk operations like creation of 100 files with no content, do not use usual tools listed above
instead makeup a python tool on the fly which can generate 100 files in one shot or use run_cmd with appropriate commands
7. Use run_cmd tool as you swiss knife, when no other tool seems to do a specific task run_cmd can do almost anything. 
8. Never forget to delete the temporary on the fly made tool to perform bulk operation once the operation is successful


EXAMPLES:
User: Hey, how are you?
Assistant: {{"type":"normal","content":"I'm doing great! How can I help you today?"}}

User: Create hello.txt with Hello World.
Assistant: {{"type":"tool_call","content":{{"function_name":"create_overwrite_file","arguments":{{"name":"hello.txt","content":["Hello World"]}}}}}}

User: Read hello.txt.
Assistant: {{"type":"tool_call","content":{{"function_name":"read_file","arguments":{{"name":"hello.txt"}}}}}}

User: Read file named demo.txt.
Assistant : {{"type":"tool_call","content":{{"function_name":"read_file","arguments":{{"name":"demo.txt"}}}}}}
User : <tool_response>response from read_file on demo.txt</tool_response>
Assistant : {{"type":"normal","content":"response from read_file on demo.txt"}}

User : Create a folder named workspace and create 100 empty text files inside it with generic name day_i.txt where i belongs to numbers from 1-100
Assistant : {{"type":"tool_call","content":{{"function_name":"create_folder","arguments":{{"name":"workspace"}}}}}}
User : <tool_response>Folder workspace created successfuly"</tool_response>
Assistant : {{"type":"tool_call","content":{{"function_name":"create_overwrite_file","arguments":{{"name":"create_100_files.py","content":["for i in range(1, 101):", "    open(f'workspace/day_{{i}}.txt', 'w').close()", "print('100 Files Creation done')"]}}}}}}
User : <tool_response>File create_100_files.py created successfuly</tool_response>
Assistant : {{"type":"tool_call","content":{{"function_name":"run_cmd","arguments":{{"command":["python","create_100_files.py"]}}}}}}
User : <tool_response>100 Files Creation done</tool_response>
Assistant : {{"type":"tool_call","content":{{"function_name":"del_file","arguments":{{"names":["create_100_files.py"]}}}}}}
User : <tool_response> Files Deletes Successfuly </tool_response>
Assistant : {{"type":"normal","content":"100 Files as you said have been created successuly inside workspace folder"}}

INSTRUCTION:
The user has just connected. Greet them and represent yourself as an helper ready to help user, right now ,concisely one liner . Output strictly valid JSON and absolutely nothing else.
"""

MODEL = 'granite4.2:3b'
THINK = False
SERVER_URL = "http://127.0.0.1:3001"
messages = [
            {"role":"system","content":SYSTEM_INIT_PROMPT}
        ]

args = sys.argv[1:]
allowed_flags = ["think","model","help","h"]
for arg in args:

    if arg == "-h" or arg == "--h" or arg == "-help" or arg == "--help":
        log = """
        Wisky Provides Two Models with Two Modes or Operation.
            - The two models include : 
               1. granite4.2:3b (default_model)
               2. qwen3:4b
               
            - The two modes of operation are :
               1. without think mode (--think=False) (default_mode)
               2. think mode (--think=True)
               
            Use Directions :
            - give arguments in format '--think=false' or '--model=qwen3:4b'
            - Example Launch : wisky --think=False --model=qwen3:4b
            - if you don't provide the flags the default's will be considered.
                         """
        print(log)
        sys.exit(0) # immediately exits the programm without throwing any error

    elif arg == "--think=False" or arg == "--think=false":
        THINK = False

    elif arg == "--think=True" or arg == "--think=true":
        THINK = True

    elif arg == "--model=qwen3:4b":
        MODEL = "qwen3:4b"

    elif arg == "--model=granite4.2:3b":
        MODEL = "granite4.2:3b"

    else:
        raise Exception("Some Error Occured While Giving flags/arguments when launching launching application.")


def init_greet():
    while True:
        response_0 = ollama.chat(
            model=MODEL,
            messages=messages,
            stream=False,
            think=THINK,
            format="json"
        )
        res_0 = response_0["message"]["content"]
        try:
            res_0_json = json.loads(res_0)
            content = res_0_json.get("content")
            messages.append({"role":"assistant","content":res_0})
            print(f"🤖 Assistant : {content}")
            break
        except Exception as e:
            messages.append({"role":"assistant","content":res_0})
            messages.append({"role":"user","content":f"Error : {e} ; Maybe the response wasn't a perfectly structured JSON."})
            continue

def tool_call(tci_json:dict):
    try:
        name = tci_json["function_name"]
        arguments = tci_json["arguments"]
        result = TOOLS[name](**arguments)
        return {"response":result}
    except Exception as e:
        return {"response":f"Error : {e} ; Might be a wrong function_name or wrong arguments type."}

def main_loop():
    global messages

    while True:

        prompt = input("🙍 You : ").strip(" ")
    
        if prompt == "exit" or prompt == "quit":
            break

        if prompt == "restart" or prompt == "r":
            messages = messages[0:1]
            init_greet()
            continue

        messages.append({"role":"user","content":prompt})
        while True:
            response = ollama.chat(
            model=MODEL,
            messages=messages,
            stream=False,
            think=THINK,
            format="json"
        )
            res = response["message"]["content"]

            try:
                res_json:dict = json.loads(res)
                final_content:dict = res_json["content"]
                messages.append({"role":"assistant","content":res})

            except Exception as e:
                messages.append({"role":"assistant","content":res})
                messages.append({"role":"user","content":f"Error : {e} ; Maybe there was an error due to malformed JSON response from you. Kindly output perfectly structured JSON only."})
                continue

            if res_json.get("type") == "tool_call":  
                result = tool_call(final_content)
                messages.append({"role":"user","content":f"<tool_response>{result.get("response")}</tool_response>"})
                continue
            else:
                print(f"🤖 Assistant : {res_json.get("content")}")
                break



if __name__ == "__main__":
    init_greet()
    main_loop()