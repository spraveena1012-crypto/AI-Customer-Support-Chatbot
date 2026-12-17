\# AI-Powered Customer Support Chatbot



An AI-powered customer support chatbot built using React, Flask, Google Gemini API, and a JSON-based Knowledge Base.



\## Features



\- Modern and responsive chatbot interface

\- AI-generated customer support responses

\- Google Gemini API integration

\- JSON-based Knowledge Base

\- Context-aware conversations

\- Product and service information

\- Pricing and refund policy assistance

\- Unknown question handling

\- Human support escalation

\- Clear chat functionality



\## Technology Stack



\*\*Frontend\*\*

\- React.js

\- Vite

\- HTML

\- CSS

\- JavaScript



\*\*Backend\*\*

\- Python

\- Flask

\- REST API



\*\*AI Integration\*\*

\- Google Gemini API

\- Google GenAI SDK



\*\*Knowledge Base\*\*

\- JSON



\## Project Structure



```text

AI-Customer-Support-Chatbot/

├── backend/

│   ├── app.py

│   └── knowledge\_base.json

├── frontend/

│   ├── src/

│   ├── package.json

│   └── vite.config.js

├── frontend-cdn/

│   └── index.html

├── .gitignore

└── README.md

```



\## Installation and Setup



\### 1. Clone the Repository



```bash

git clone https://github.com/spraveena1012-crypto/AI-Customer-Support-Chatbot.git

cd AI-Customer-Support-Chatbot

```



\### 2. Backend Setup



```bash

python -m venv venv

```



Activate the virtual environment:



\*\*Windows:\*\*

```bash

venv\\Scripts\\activate

```



Install dependencies:



```bash

pip install flask flask-cors python-dotenv google-genai

```



Create a `.env` file inside the backend folder:



```env

GEMINI\_API\_KEY=your\_api\_key\_here

```



Start the backend:



```bash

cd backend

python app.py

```



\### 3. Frontend Setup



Open another terminal:



```bash

cd frontend

npm install

npm run dev

```



Open the local URL displayed by Vite.



\## Security



\- API keys are stored in environment variables.

\- `.env` files are excluded from Git using `.gitignore`.

\- Never upload API keys to GitHub.



\## Author



\*\*Praveena S.\*\*



B.E. Computer Science and Engineering



GitHub: https://github.com/spraveena1012-crypto



\---



\*Developed as an AI-powered customer support application using Generative AI.\*

