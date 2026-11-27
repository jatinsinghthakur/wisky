import { useEffect, useState, useRef } from "react";
import "./App.css";
import "./comps.css";
import { Loader } from "./comps.jsx";
import { callAI, reset, select_model, toggle_think_mode } from "./agent.js"


function App() {
  const [theme, setTheme] = useState("light");
  const [input, setInput] = useState("");
  const [model, setModel] = useState("granite4.2:3b");
  const [thinkMode, setThinkMode] = useState(false);
  const [chat, setChat] = useState([]); // objects {"role":"user/assistant","content":"..."}
  const userInputRef = useRef("");
  const inputField = useRef(null); // only here to focus dynamically over the text field when press keys anywhere on screen

  /* This block of refs is controlling the custom scrolling animation */
  const chat_box = useRef(null);
  const currentY = useRef(0);
  const targetY = useRef(0);

  const thumb = useRef(null);
  const current_thumbY = useRef(0);
  const thumbY = useRef(0);
  /* block of custom scrolling refs ends here */

  const [show_welcome_box, setShow_welcome_box] = useState(true);
  const requested = useRef(false);


  function handleNewChat(e) {
    if (show_welcome_box) {
      return;
    }
    if (requested.current) {
      return;
    }
    reset();
    setShow_welcome_box((_) => true);
    thumbY.current = 0;
    targetY.current = 0;

    setChat((_) => []);

  }

  useEffect(() => {
    // in case there is already some content in chat so we have to show it directly instead of going through welcome 
    // screen , so we disable the welcome_box.
    if (chat.length !== 0) {
      setShow_welcome_box((_) => false);
    }
  }, [])

  useEffect(() => {
    userInputRef.current = input;
  }, [input])

  function handleTheme(e) {
    let theme_classnames = ["main-container", "mode", "theme-button", "model-selection-box", "input-box", "chat_control_button", "chat-box-wrapper", "thumb"];

    theme_classnames.forEach((classname) => {
      let element = document.querySelector(`.${classname}`);
      if (theme == "light") {
        element.classList.add(`_${classname}`);
      }
      else {
        element.classList.remove(`_${classname}`)
      }
    })
    const root = document.documentElement;
    (theme == "light") ? root.style.setProperty("--dots-color", "white") : root.style.setProperty("--dots-color", "black");
    setTheme((prev) => (prev == "light") ? "dark" : "light");
  }

  async function getResponse(prompt) {
    setChat((prev) => {
      prev = [...prev, { "role": "assistant", "content": "placeholder"}];
      return [...prev];
    })
    let res = await callAI(prompt);
    requested.current = false;
    setChat((prev) => {
      prev[prev.length - 1] = { "role": "assistant", "content": res };
      return [...prev];
    })
  }

  function handleUserInput(e) {

    if (requested.current) { return; }
    if (input.trim(" ") == "") {
      // toast here
      return;
    }
    if (chat.length == 0) {
      setShow_welcome_box((_) => false);

    }
    let prompt = `${input}`;
    setChat((prev) => [...prev, { "role": "user", "content": input }]);
    setInput((_) => "");
    requested.current = true;
    getResponse(prompt);
  }

  function handleKeyDown(e) {
    if (e.key == "Enter") {
      if (requested.current) { return; }
      if (userInputRef.current.trim(" ") == "") {
        // toast here
        return;
      }
      if (chat.length == 0) {
        setShow_welcome_box((_) => false);
      }
      const prompt = `${userInputRef.current}`;
      setChat((prev) => [...prev, { "role": "user", "content": userInputRef.current }])
      setInput((_) => "");
      requested.current = true;
      getResponse(prompt);
    }

    inputField.current.focus()

  }


  useEffect(() => {

    function resizeThumb() {
      // resizing thumb dyanimcally according to the scroll height
      const M = 350;
      const m = 20;
      const h = document.querySelector(".chat-box-wrapper").clientHeight;
      const e = 4000; // decides how fast will the thumb change its height more the value slower it changes.
      const x = chat_box.current.scrollHeight - h;
      const y = ((M - m) / (h - e)) * (x - h) + M;

      if (x <= 0) {
        document.querySelector(".scrollbar").style.visibility = "hidden";
      }
      else {
        document.querySelector(".scrollbar").style.visibility = "visible";

        if (y <= 20) {
          thumb.current.style.height = `${20}px`;
        }
        else {
          thumb.current.style.height = `${y}px`;
        }
      }
    }
    function autoScroll() {
      // auto scrolls to get the new content into view
      const maxScrollHeight = chat_box.current.scrollHeight - document.querySelector(".chat-box-wrapper").clientHeight;
      if (maxScrollHeight <= 0) { return; }
      targetY.current = maxScrollHeight;
      thumbY.current = document.querySelector(".scrollbar").clientHeight - thumb.current.clientHeight - 5;
    }
    resizeThumb();
    autoScroll();


  }, [chat])


  /* handler for custom scrolling behaviour */
  useEffect(() => {
    window.addEventListener("wheel", handleWheel, { passive: false });
    window.addEventListener("keydown", handleKeyDown); // event listener to catch enter key press to send user input


    function animateScroll() {
      currentY.current += (targetY.current - currentY.current) * 0.06;
      current_thumbY.current += (thumbY.current - current_thumbY.current) * 0.1;
      chat_box.current.style.transform = `translateY(${-currentY.current}px)`;
      thumb.current.style.transform = `translateY(${current_thumbY.current}px)`;
      requestAnimationFrame(animateScroll);
    }
    requestAnimationFrame(animateScroll);


    return () => {
      window.removeEventListener("wheel", handleWheel);
      window.removeEventListener("keydown", handleKeyDown);
      cancelAnimationFrame(animateScroll);
    }
  }, [])

  function handleWheel(e) {
    e.preventDefault();
    const maxScrollHeight = chat_box.current.scrollHeight - document.querySelector(".chat-box-wrapper").clientHeight;
    if (maxScrollHeight <= 0) {
      targetY.current = 0;
    }

    else if ((targetY.current + e.deltaY) <= 0) {
      targetY.current = 0;
    }

    else if ((targetY.current + e.deltaY) >= maxScrollHeight) {
      targetY.current = maxScrollHeight;
    }

    else {
      targetY.current += e.deltaY;
    }
    // below is the line incrementing the scrollbar's thumb's position 
    thumbY.current = ((document.querySelector(".scrollbar").clientHeight - thumb.current.clientHeight - 5) / maxScrollHeight) * targetY.current;
  }

  /* helps select models dyanmically through gui selection box */
  useEffect(() => {
    select_model(model);
    toggle_think_mode(thinkMode);
  }, [model, thinkMode])

  function handleModelSelection(e) {
    if (requested.current) { return; }
    setModel((_) => e.target.value);
  }

  function handleThinkMode(e) {
    setThinkMode((prev) => !prev);
  }

  useEffect(() => {
    const mode = document.querySelector(".mode");
    const color = (theme == "dark") ? "rgb(0 131 89)" : "rgb(85 255 200)";

    if (thinkMode == true) {
      mode.style.backgroundColor = color;
    }
    else {
      mode.style.backgroundColor = "transparent";
    }

  }, [thinkMode, theme])


  /* below functions are handling the thumb's sliding scrolls */

  const prevMousePos = useRef(null);

  function handleMouseMove(e) {
    chat_box.current.style.userSelect = 'none';
    const maxScrollHeight = chat_box.current.scrollHeight - document.querySelector(".chat-box-wrapper").clientHeight;
    let deltaY = e.clientY - prevMousePos.current;
    prevMousePos.current = e.clientY;
    if ((thumbY.current + deltaY) <= 0 || (thumbY.current + deltaY) >= (document.querySelector(".scrollbar").clientHeight - thumb.current.clientHeight - 5)) {
      return;
    }
    thumbY.current += deltaY;
    targetY.current = thumbY.current / ((document.querySelector(".scrollbar").clientHeight - thumb.current.clientHeight - 5) / maxScrollHeight)
  }

  function handleMouseDown(e) {
    prevMousePos.current = e.clientY;
    window.addEventListener("mousemove", handleMouseMove);
    window.addEventListener("mouseup", handleMouseUp);
  }

  function handleMouseUp(e) {
    chat_box.current.style.userSelect = 'auto';
    window.removeEventListener("mousemove", handleMouseMove);
    window.removeEventListener("mouseup", handleMouseUp);
  }



  return (
    <main className="main-container">

      <header>
        <div className="name-container">
          <h1>Wisky</h1>
          <div className="model_info_container">
            <select onChange={handleModelSelection} value={model} name="select" id="models" className="model-selection-box">
              <option value="granite4.2:3b" >granite4.2:3b</option>
              <option value="qwen3:4b">qwen3:4b</option>
            </select>
            <div onClick={(handleThinkMode)} className="mode">think</div>
          </div>
        </div>
        <div className="button-wrapper">
          <div className="newchat-button" onClick={handleNewChat}><span>📝</span></div>
          <div onClick={handleTheme} className="theme-button"><span>{(theme == "light") ? "🌙 Dark" : "☀️ Light"}</span></div>
        </div>
      </header>

      <div className="chat-box-wrapper">
        {(show_welcome_box) ? <div className="welcome_box">
          <div className="welcome_text">What's on your mind today?</div>
          <div className="greeting">Hey! I am Wisky, Ready to Help you with various tasks on your local machine such as creating file,folder etc. You can try me, go ahead.</div>
        </div> : ""}
        <div className="scrollbar">
          <div onMouseDown={handleMouseDown} ref={thumb} className="thumb"></div>
        </div>

        <div className="chat-box" ref={chat_box}>
          {
            chat.map((value, index) => {
              return <div key={index} className={`${value.role} chat_messages`}>{(value.content=="placeholder")?<Loader pretext="waiting"/>:<p style={{whiteSpace:"pre-line"}}>{value.content}</p>}</div>
            })
          }
        </div>
      </div>

      <div className="input-box">
        <input ref={inputField} value={input} onChange={(e) => { setInput((_) => e.target.value) }} type="text" name="user-input" id="user-input-id" placeholder="type here ..." />
        <div onClick={handleUserInput} className="chat_control_button"><span>Send</span></div>
      </div>

    </main>
  )
}

export default App;