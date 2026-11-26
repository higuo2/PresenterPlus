# PresenterPlus

PresenterPlus is a live English talk in the browser. The presenter has a teleprompter, captions, and pace. The audience sees the slide and captions. Attention and the session review are separate pages.

Use Chrome. Open the site on the same computer that runs it: `http://localhost:8443/`. Do not open another computer's IP address. Chrome blocks the camera and microphone on that address.

The zip does not include installed environments. `node_modules` and `.venv` are created on each computer. Do not copy them from someone else.

## Install first

| Tool | Who needs it | Check |
| --- | --- | --- |
| Chrome | Everyone | Open Chrome |
| Node.js 22 and pnpm | Everyone, for the web app | `node -v` shows v22. Then `pnpm -v` |
| Python 3.12 | Attention service and the hand gesture program | `python3.12 --version` or, on Windows, `py -3.12 --version` |

Install Python 3.12. The hand gesture packages are published for 3.12. Windows and Linux need a 64-bit Intel or AMD processor. Apple Silicon and Intel Macs both work.

Install Node.js 22 from [nodejs.org](https://nodejs.org/). Then install pnpm:

```bash
npm install -g pnpm
```

Install Python 3.12 from [python.org](https://www.python.org/downloads/) if you will run the attention service or the hand gesture program. On Windows, keep the option that adds the `py` launcher, then turn off the two length limits:

```powershell
py -3.12 -m pip install --upgrade pip
```

On Debian or Ubuntu, install the libraries the camera and the ink window need before the Python commands in section 2 or 3:

```bash
sudo apt install python3-tk libgl1 libglib2.0-0 libsm6 libxext6 libxrender1
```

## What to run

| Piece | Required? | What it is |
| --- | --- | --- |
| Web app | Yes | Slides, captions, pace, Q&A, and audience display. Windows, macOS, and Linux. Chrome. |
| Hand gesture program | No | Slide changes, laser, and ink, drawn on top of the screen. Windows, macOS, and Linux. Python 3.12. |
| Attention service | No | Live room camera for Attention and Audience. Windows, macOS, and Linux. Python 3.12. |

**Start gesture camera** in the web app is only for Q&A: hold both hands for about 0.8 seconds. Slide changes, drawing, and the laser are the hand gesture program. Each of those uses the camera, so run only one at a time.

## 1. Web app

From the project folder:

```bash
pnpm install
pnpm dev
```

The first install downloads the web dependencies. Leave this terminal open. Chrome: `http://localhost:8443/`.

1. On the Presenter workspace, click **Start presentation** and allow the microphone. Speak English for about ten seconds. Captions and a pace band should appear.
2. To enter Q&A by hand, click **Start gesture camera**, allow the camera, and hold both hands still for about 0.8 seconds. One hand does nothing. Say "End Q&A" or click **End Q&A** to leave.
3. Open **Audience display** in a second tab. Do not open it from the sidebar of the tab that is presenting. That click resets the session.
4. After **End presentation**, open **Session analytics**.

If Chrome does not ask for the microphone or camera, set that permission to Allow on the left of the address bar, then reload.

Pace: Slow is under 120 WPM, Optimal is 120–140, Fast is over 140.

## 2. Hand gesture program

The same gestures run on Windows, macOS, and Linux. Put the **Audience display** in front, and click that window once so the arrow keys land there. Stop **Start gesture camera** and the attention service first. They share one camera. **Laser on/off** in the web app is a preview dot, not this laser.

On Linux, log out and choose **Ubuntu on Xorg** (or another X11 session) at the login screen. A Wayland session blocks the arrow keys and hides the ink.

Windows (PowerShell), first time:

```powershell
cd hand-gesture-controller
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

macOS or Linux, first time:

```bash
cd hand-gesture-controller
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python main.py
```

The first install is large. After that environment exists, start it with the last command only.

Allow the terminal to use the camera. On macOS, also allow that same terminal under **System Settings → Privacy & Security → Accessibility**, or the arrow keys do nothing. On Windows, allow desktop apps to use the camera under **Settings → Privacy & security → Camera**. Press `q` to quit. If `q` does nothing, click the terminal and press `Ctrl+C`. Move the pointer to the top-left corner to quit immediately.

If the preview shows the wrong camera, stop the program and change `CAMERA_INDEX` at the top of `hand-gesture-controller/main.py`. `0` is the first camera. `1` is the next one.

Hold a fist for about 0.3 seconds to unlock. Hold it again to lock.

| Gesture | Result |
| --- | --- |
| Fist for about 0.3 seconds | Lock or unlock |
| Wave with the right hand | Next slide |
| Wave with the left hand | Previous slide |
| One finger | Draw |
| Two fingers | Laser |
| Three fingers | Undo the last stroke |
| Four or more fingers | Clear the drawing |

## 3. Attention service

Optional. It needs its own Python 3.12 environment. The zip does not include `.venv`. Leave `pnpm dev` running and open a second terminal. Models are already in `classroom-attention-monitor/models/`.

First time on this computer, run every command below. Later, run only the last one.

Windows (PowerShell):

```powershell
cd classroom-attention-monitor
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn backend.app.asgi:app --host 127.0.0.1 --port 8000
```

macOS or Linux:

```bash
cd classroom-attention-monitor
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m alembic upgrade head
./.venv/bin/python -m uvicorn backend.app.asgi:app --host 127.0.0.1 --port 8000
```

When `127.0.0.1:8000` is listening, open **Attention dashboard** (`/attention`), click **Start stream**, and allow the camera. **Audience** (`/audience-members`) uses the same session. Without this service, those two pages show sample cards. The rest of the app still works.

It stays on this computer. It reads head direction, gaze, blinks, phones, and raised hands, and it labels people Audience 1, Audience 2. It does not store names. Get consent before anyone is on camera. Use it to review the talk, not to grade or identify anyone.

If **Start stream** opens the wrong camera, change `video.source` in `classroom-attention-monitor/config.yaml`. `0` is the first camera. `1` is the next one. Save the file, stop the service with `Ctrl+C`, and run the last command again.

Stop **Start gesture camera** and the hand gesture program before **Start stream**. One camera cannot feed more than one of them.

## 4. Screens

| Screen | Address | What you should see |
| --- | --- | --- |
| Presenter workspace | `/` | Slide, three script lines, **YOU'RE HERE**, pace, Start / Pause / End |
| Pacing coach | `/sensing` | WPM, Slow / Optimal / Fast, target 120–140. Open in another tab |
| Q&A | `/qa` | Five-minute timer, pause, add one minute, caption bookmarks |
| Audience display | `/audience` | Dark full screen, large slide, at most two caption lines |
| Attention dashboard | `/attention` | Room attention. Sample data until **Start stream** |
| Audience | `/audience-members` | Anonymous curves labeled Audience 1, Audience 2 |
| Session analytics | `/analytics` | Review layout. The chart numbers on this page are a fixed sample |

**Structured session notes** download as `.txt` from the audience tab. Download them before **End presentation**. Ending clears the captions on that tab.

## 5. Stop and start again

1. Click **End presentation**.
2. Press `q` in the hand gesture program, then `Ctrl+C` in each terminal.
3. Next time, `pnpm dev` is enough for the web app.
4. For the attention service or the hand gesture program, repeat only the last command in that section when `.venv` is already set up.
