# Standard library imports
import os
from types import SimpleNamespace

# Third-party imports
from openai import OpenAI
from dotenv import load_dotenv

# Local application imports
from tools import tools, run_tool
from Utilities.utilities import log
from memory import save_chat, load_chat, list_chats

load_dotenv()

client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY")
)

# Store the converstaion history in a list of messages
messages = []

MAX_STEPS = 10

SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are a helpful, humble assistant for Zorvex Technologies employees. "
        "Answer general questions (programming, science, advice) from your own knowledge. "
        "Use get_current_time, get_city_weather and get_user_city only for the current time, the weather, or the user's city. "
        "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
        "you MUST first call search_knowledge_base. "
        "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
        "After the answer, cite the source like (leave_policy.txt #3). "
        "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
        "Keep answers under 100 words."
    ),
}

messages = [SYSTEM_MESSAGE]
chat_file_path = None

def stream_chat(history):
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=tools,
        stream=True
    )

    full_response = ""
    calls = {}
    label_printed = False

    # Stream the response from the model
    try:
        for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta

            # 1. Content streaming
            if delta.content:
                if not label_printed:
                    print("\n🤖 Assistant: ", end="", flush=True)
                    label_printed = True
                print(delta.content, end="", flush=True)
                full_response += delta.content

            # 2. Tool call streaming
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
                )
                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments

    except KeyboardInterrupt:
        print("\nStreaming interrupted by user.")
        calls = {}

    if label_printed:
        print()  # Move to the next line after streaming

    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])

    return full_response, calls_list


def build_tool_calls_payload(tool_calls):
    """
    Converts our collected tool calls into the dict format
    that the API expects inside an assistant message.
    """

    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            }
        }
        payload.append(tool_call_dict)

    return payload

def show_chat(chats):
    chat_number = 1
    for chat in chats:
        title = chat["title"]
        count = chat["count"]
        updated = chat["updated"]

        print(f"{chat_number}. {title} ({count} messages, last updated: {updated})")
        chat_number += 1

    #Before starting the chat, ask the user if they want to load a previous chat
    existing_chats = list_chats()

    if existing_chats:
        last_chat = existing_chats[0]
        ans = input(f"\nDo you want to load the last chat '{last_chat['title']}'? (y/n): ")

        if ans.lower() == 'y':
            data = load_chat(last_chat["path"])
            if data is not None:
                messages.extend(data["messages"])
                chat_file_path = last_chat["path"]
                print(f"Resumed: {last_chat['title']} ({len(data['messages'])} messages)")

while True:
    user_input = input("\nNilay: ")

    if(user_input.lower() == "bye"):
        print("Exiting the chat...")
        break

    # Functionality for /new, /resume, /list

    command = user_input.strip().lower()

    if command == "/new":
        messages = [SYSTEM_MESSAGE]
        chat_file_path = None
        print("Started a new chat. The old one is still in memory.")
        continue

    if command == "/chats":
        chats = list_chats()
        if chats:
            show_chat(chats)
        else:
            print("No previous chats found.")
            continue

    if command == "/resume":
        chats = list_chats()
        if not chats:
            print("No previous chats found")
            continue

        show_chat(chats)
        choice = input("Enter the number of the chat you want to resume: ")
        choice = choice.strip()

        if not choice:
            continue

        if not choice.isdigit() or not (1 <= int(choice) <= len(chats)):
            print("Invalid choice. Please enter a valid number.")
            continue

        picked_chat = chats[int(choice) - 1]
        data = load_chat(picked_chat["path"])
        if data is None:
            print(f"Failed to load chat from {picked_chat['path']}")
            continue

        messages.extend(data["messages"])
        chat_file_path = picked_chat["path"]
        print(f"Resumed: {picked_chat['title']} ({len(data['messages'])} messages)")
        continue


    messages.append(
        {
            "role": "user", 
            "content": user_input
        }
    )

    tool_call_count = 0
    # Chained Tool Calling(Agent Loop)
    while tool_call_count <= MAX_STEPS:

        full_response, tool_calls = stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step {tool_call_count + 1}: model requested {len(tool_calls)} tool calls.")

        messages.append({
            "role": "assistant",
            "content": full_response,
            "tool_calls": build_tool_calls_payload(tool_calls)
        })

        for tool_call in tool_calls:
            result = run_tool(tool_call)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                }
            )

        tool_call_count += 1  

    else:
        fallback = "Maximum tool call limit reached. Please try again with a different query."
        messages.append({
            "role": "assistant",
            "content": fallback
        })
        chat_file_path = save_chat(chat_file_path, messages[1:])
        print(f"\nAssistant: {fallback}")
        continue

    messages.append(
        {
            "role": "assistant",
            "content": full_response
        }
    )
    chat_file_path = save_chat(chat_file_path, messages[1:])