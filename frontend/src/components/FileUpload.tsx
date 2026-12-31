import { useState } from "react";
import { uploadDocument } from "../services/api";

export default function FileUpload() {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const handleUpload = async (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    const file = event.target.files?.[0];

    if (!file) return;

    try {
      setLoading(true);

      const result = await uploadDocument(file);

      setMessage(result.message);
    } catch {
      setMessage("Upload failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>Upload your PDF</h2>

      <input
        type="file"
        accept=".pdf,application/pdf"
        onChange={handleUpload}
      />

      {loading && <p>Processing document...</p>}

      <p>{message}</p>
    </div>
  );
}