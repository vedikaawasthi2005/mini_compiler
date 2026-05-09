import { useState } from "react";
import axios from "axios";

function App() {
  const [code, setCode] = useState("");
  const [tokens, setTokens] = useState([]);
  const [symbolTable, setSymbolTable] = useState({});
  const [errors, setErrors] = useState([]);

  const analyzeCode = async () => {
    try {
      const res = await axios.post("http://127.0.0.1:5000/analyze", {
        code: code,
      });

      setTokens(res.data.tokens);
      setSymbolTable(res.data.symbol_table);
      setErrors(res.data.errors);
    } catch (err) {
      alert("Backend not connected!");
    }
  };

  return (
    <div style={{ padding: "20px", fontFamily: "Arial" }}>
      <h2>Mini C Compiler</h2>

      {/* Code Input */}
      <textarea
        rows="20"
        cols="60"
        placeholder="Enter C code here..."
        value={code}
        onChange={(e) => setCode(e.target.value)}
      />

      <br /><br />

      <button onClick={analyzeCode}>Analyze</button>

      {/* Tokens */}
      <h3>Tokens</h3>
      <table border="1" cellPadding="5">
        <thead>
          <tr>
            <th>Line</th>
            <th>Col</th>
            <th>Type</th>
            <th>Value</th>
          </tr>
        </thead>
        <tbody>
          {tokens.map((t, i) => (
            <tr key={i}>
              <td>{t[0]}</td>
              <td>{t[1]}</td>
              <td>{t[2]}</td>
              <td>{t[3]}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {/* Symbol Table */}
      <h3>Symbol Table</h3>
      <table border="1" cellPadding="5">
        <thead>
          <tr>
            <th>Name</th>
            <th>Type</th>
            <th>Line</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(symbolTable).map(([key, val], i) => (
            <tr key={i}>
              <td>{key}</td>
              <td>{val.type}</td>
              <td>{val.line}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {/* Errors */}
      <h3>Errors</h3>
      {errors.length === 0 ? (
        <p>No errors</p>
      ) : (
        <ul>
          {errors.map((e, i) => (
            <li key={i}>{e}</li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default App;