import FileUpload from "./components/FileUpload";
import ChatWindow from "./components/ChatWindow";

function App() {
  return (
    <div>
      <h1>AskMyDocs</h1>

      <FileUpload />

      <hr />

      <ChatWindow />
    </div>
  );
}

export default App;