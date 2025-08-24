\# 🔐 Password Strength Analyzer + Custom Wordlist Generator



\## 📌 Project Overview

This project is a Python-based tool that can \*\*analyze password strength\*\* and \*\*generate custom wordlists\*\*.  

It helps users understand why strong, unpredictable passwords are important and demonstrates how attackers often build wordlists from personal information.



The project has two main features:



1\. \*\*Password Strength Check (`check`)\*\*  

&nbsp;  - Calculates password entropy (in bits).  

&nbsp;  - Applies penalties for weak patterns (e.g., common passwords, sequences like `123`, repeated patterns like `aaa`).  

&nbsp;  - Estimates how long it might take to crack the password.  

&nbsp;  - Gives feedback and improvement tips.



2\. \*\*Custom Wordlist Generator (`wordlist`)\*\*  

&nbsp;  - Creates a list of possible password candidates based on user-provided tokens.  

&nbsp;  - Supports personal details like `name`, `date of birth`, `pet name`, plus extra tokens (e.g., hometown, college).  

&nbsp;  - Adds variations with \*\*leetspeak\*\* (`a` → `@`, `e` → `3`), \*\*different casing\*\*, \*\*year suffixes\*\*, and \*\*digit tails\*\*.  

&nbsp;  - Saves the generated list into a `.txt` file.



---



\## ⚙️ Requirements

\- Python \*\*3.10+\*\* (tested on \*\*3.13.3\*\*).  

\- Uses only the Python standard library (no extra installations required).  



---



\## 🚀 Usage



Open a terminal (Command Prompt or PowerShell in Windows) inside the project folder, then run:



\### 1) Password Strength Check

Analyze any password:



```bash

python password\_tool.py check -p "YourPasswordHere"




python password\_tool.py check -p "Rohan@2025"



=== Password Strength Report ===

Password        : Rohan@2025

Entropy (bits)  : 52.11

Score (0–4)     : 2 (Fair)

Rough crack time: ~13.2 years



Feedback:

\- Use at least 12–16 characters.

\- Good job! Consider using a passphrase (4+ random words).



2\) Generate a Custom Wordlist



Create a wordlist from personal details:



python password\_tool.py wordlist --name Rohan --dob 2002 --pet Bruno -o wordlist.txt





--name → Person’s name/nickname



--dob → Year or date string (e.g., 2002, 20000101)



--pet → Pet’s name



--extra → Additional tokens (college, hometown, company, etc.)



-o → Output file name (default: custom\_wordlist.txt)



--limit → Maximum number of generated entries (default: 5000)



Example:



python password\_tool.py wordlist --name Rohan --dob 2002 --pet Bruno --extra Kozhikode College -o my\_wordlist.txt





This will generate my\_wordlist.txt containing thousands of variations like:



Rohan2002

Bruno2002

Kozhikode@123

College99

rohanbruno

Bruno\_Rohan

R0han@2022









