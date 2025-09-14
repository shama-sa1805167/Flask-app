import requests

API_URL = "https://api.fanar.qa/v1/chat/completions"
API_KEY = "tAboHqlkKtEBQQpyM44HNP30nE4gTgXd"  # load from env later

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def chat_with_fanar():
    conversation = []  # storage 

    print("chat with fanar\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Ending chat.. . . . .")
            break

        #add input to history
        conversation.append({"role": "user", "content": user_input})

        response = requests.post(
            API_URL,
            headers=headers,
            json={
                "model": "Fanar",  # model name
                "messages": conversation
            }
        )

        if response.status_code == 200:
            data = response.json()
            fanar_reply = data["choices"][0]["message"]["content"]

            print(f"FANAR: {fanar_reply}\n")

            # Add FANAR reply to history
            conversation.append({"role": "assistant", "content": fanar_reply})

        else:
            print(" Error:", response.status_code, response.text)
            break

if __name__ == "__main__":
    chat_with_fanar()
