import { useState, type FormEvent } from "react";
import { apiRequest } from "../../services/api-client";

type AssistantAnswer = {
  status: string;
  answer: string;
  limitations: string[];
};

type RecognitionResult = ArrayLike<ArrayLike<{ transcript: string }>>;
type Recognition = {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((event: { results: RecognitionResult }) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
  start: () => void;
};

export function AssistantPage() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<AssistantAnswer | null>(null);
  const [busy, setBusy] = useState(false);
  const [listening, setListening] = useState(false);
  const [error, setError] = useState("");

  const ask = async (event: FormEvent) => {
    event.preventDefault();
    if (!question.trim() || busy) return;
    setBusy(true);
    setError("");
    try {
      setAnswer(await apiRequest<AssistantAnswer>("/api/v1/assistant/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question.trim() }),
      }));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "The assistant is unavailable.");
    } finally {
      setBusy(false);
    }
  };

  const dictate = () => {
    const speechWindow = window as Window & {
      SpeechRecognition?: new () => Recognition;
      webkitSpeechRecognition?: new () => Recognition;
    };
    const Speech = speechWindow.SpeechRecognition ?? speechWindow.webkitSpeechRecognition;
    if (!Speech) {
      setError("Voice input is not supported by this browser. Type your question instead.");
      return;
    }
    const recognition = new Speech();
    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.onresult = (event) => setQuestion(event.results[0]?.[0]?.transcript ?? "");
    recognition.onerror = () => { setError("Microphone input could not be recognized."); setListening(false); };
    recognition.onend = () => setListening(false);
    setError("");
    setListening(true);
    recognition.start();
  };

  const speak = () => {
    if (!answer || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(new SpeechSynthesisUtterance(answer.answer));
  };

  return (
    <section className="assistant-page">
      <p className="eyebrow">Merchant Intelligence</p>
      <h1>Ask your business assistant</h1>
      <p className="page-description">Ask about recorded collections and expenses. You can speak your question and listen to the answer.</p>
      <form className="assistant-form" onSubmit={(event) => void ask(event)}>
        <label htmlFor="assistant-question">Your question</label>
        <textarea id="assistant-question" maxLength={2000} onChange={(event) => setQuestion(event.target.value)} placeholder="How much was recorded in collections this month?" value={question} />
        <div className="assistant-actions">
          <button className="button button-secondary" disabled={listening} onClick={dictate} type="button">{listening ? "Listening…" : "🎙 Speak"}</button>
          <button className="button button-primary" disabled={busy || !question.trim()} type="submit">{busy ? "Thinking…" : "Ask"}</button>
        </div>
      </form>
      {error && <p className="inline-error" role="alert">{error}</p>}
      {answer && <article aria-live="polite" className="assistant-answer"><span className="demo-pill">{answer.status.replaceAll("_", " ")}</span><p>{answer.answer}</p>{answer.limitations.length > 0 && <ul>{answer.limitations.map((item) => <li key={item}>{item}</li>)}</ul>}<button className="text-button" onClick={speak} type="button">🔊 Read answer</button></article>}
      <p className="assistant-note">Answers use recorded demo data. This assistant does not access other UPI apps, bank accounts, or cash records, and does not forecast future activity.</p>
    </section>
  );
}
