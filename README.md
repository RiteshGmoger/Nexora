# Nexora CareerBridge

Nexora helps college students find a job they can prepare for. It brings together a confirmed student profile, public employer listings, a clear match explanation, and a study plan that stays linked to the selected job.

Built for the **TECHSIEGE Career and Placement Readiness Coach** challenge.

```text
Confirm my profile → Find a job → Check listed requirements → Practise the gaps → Track my application
```

## Start on Ubuntu

You need Python 3.11+, Node.js 22.12+ with npm, and Poppler for PDFs. Install Python, its virtual environment package and Poppler if needed.

```bash
sudo apt install python3 python3-venv poppler-utils
cd ~/Downloads/Nexora
./start
```

Open [Nexora in your browser](http://localhost:5173). The first run installs project dependencies, applies database migrations and prepares the labelled demo. Use `curl -fsS http://127.0.0.1:8087/api/health` to check the backend. Stop with **Ctrl+C** in the terminal that started it. Run `./start` again to restart.

## Try one complete journey

1. Create a student account. Connect **DeepSeek** for a direct key, or **AgentRouter → Claude Code (Roamies)** if your AgentRouter key uses the Roamies route. **Connect** checks the provider. Paste the key into the web form.
2. Upload a PDF or DOCX up to 5 MB, or choose **Enter details myself**. Check the draft and save it. Try a sample profile such as BTech Computer Science, graduating in 2028, with Python and SQL.
3. Type **Find jobs**. Open **What I checked** to see the search count and filters. Try **Find software engineering internships in Bengaluru** with AI connected, or set filters in **Find jobs**.
4. Open **View details**. Read **Can I apply?** and **Get ready for this job** to see the evidence behind the match and up to three practice priorities. From the full listing page, select **Check my match** first.
5. Choose **Make a study plan**, set a duration, then save and complete a task. Return to the original listing from the plan. If it includes a short skill check, its link opens the question prompt in chat.
6. Use **Ask Nexora** for role-specific resume feedback or a mock interview. Use **Save job** and **Saved** to track your application. The application link opens the employer's site.

Use **Continue without AI** for profile setup, job browsing, matching, study plans, local skill checks and application tracking. The [showcase](http://localhost:5173/showcase) uses labelled synthetic data so judges can follow a repeatable example.

## What the results mean

- **Sources** are configured public Greenhouse, Lever and Ashby feeds. A job seen in a feed and an application page checked by Nexora are two separate records.
- **Match** reports coverage of the skills Nexora can parse in the posting. Missing or unclear eligibility fields may need an employer check. A score never predicts a hiring decision.
- **Interview material** is separated into official sources, candidate reports where available, and labelled practice. In-app reminders use India time.

## Project guide

- [Master guide with prompts, file map, architecture, data flow and judge Q&A](docs/NEXORA_MASTER_GUIDE.md)
- [Hackathon presentation](docs/NEXORA_HACKATHON.pptx)
- [Test commands and dated results](docs/TEST_PLAN.md)
- [Privacy and credential handling](docs/SECURITY.md)
- [Third-party contributions and licences](docs/THIRD_PARTY_ATTRIBUTIONS.md)
- [Optional configuration](.env.example)
