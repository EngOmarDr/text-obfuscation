import { useState, useMemo } from 'react';
import {
  Shield,
  FileText,
  Upload,
  Download,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  Copy,
  Check,
  RefreshCw,
  FileCode,
  FileSpreadsheet,
  File,
  Tag,
  Plus,
  X,
  ChevronDown,
  ChevronUp,
  Table,
} from 'lucide-react';

const SAMPLE_TEXTS = {
  en: "Johnathan Smith is a senior engineer at Microsoft in Seattle. On Monday, he met with Sarah Connor from OpenAI in New York to discuss a partnership.",
  ar: "التقى الدكتور أحمد المنصور برئيس شركة اوبر في الرياض لمناقشة المشاريع المستقبلية مع وفد من جامعة الملك فهد."
};

const DEFAULT_STANDARD_CATEGORIES = {
  bert: ["PER", "ORG", "LOC", "MISC"],
  arabic: ["PER", "ORG", "LOC"]
};

export default function App() {
  const [inputMode, setInputMode] = useState('text');
  const [text, setText] = useState(SAMPLE_TEXTS.en);
  const [file, setFile] = useState(null);
  const [model, setModel] = useState('bert');
  const [style, setStyle] = useState('fake');

  const [selectedStandardCategories, setSelectedStandardCategories] = useState(DEFAULT_STANDARD_CATEGORIES.bert);
  const [glinerTags, setGlinerTags] = useState(["person", "organization", "location", "date"]);
  const [newTagInput, setNewTagInput] = useState('');

  const [showJsonInspector, setShowJsonInspector] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [copiedText, setCopiedText] = useState(false);
  const [copiedJson, setCopiedJson] = useState(false);
  const [dragOver, setDragOver] = useState(false);

  const handleModelChange = (newModel) => {
    setModel(newModel);
    if (newModel === 'arabic') {
      setText(SAMPLE_TEXTS.ar);
      setSelectedStandardCategories(DEFAULT_STANDARD_CATEGORIES.arabic);
    } else if (newModel === 'bert') {
      setText(SAMPLE_TEXTS.en);
      setSelectedStandardCategories(DEFAULT_STANDARD_CATEGORIES.bert);
    }
  };

  const toggleStandardCategory = (cat) => {
    setSelectedStandardCategories(prev =>
      prev.includes(cat) ? prev.filter(c => c !== cat) : [...prev, cat]
    );
  };

  const addGlinerTag = (tagToAdd) => {
    const trimmed = tagToAdd.trim().toLowerCase();
    if (trimmed && !glinerTags.includes(trimmed)) {
      setGlinerTags(prev => [...prev, trimmed]);
    }
    setNewTagInput('');
  };

  const removeGlinerTag = (tagToRemove) => {
    setGlinerTags(prev => prev.filter(t => t !== tagToRemove));
  };

  const handleFileDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const validateAndSetFile = (f) => {
    const ext = f.name.substring(f.name.lastIndexOf('.')).toLowerCase();
    if (['.docx', '.txt', '.pdf'].includes(ext)) {
      setFile(f);
      setError(null);
    } else {
      setError("Please upload a .docx, .txt, or .pdf file.");
    }
  };

  const handleProcess = async () => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const activeCategories = model === 'gliner' ? glinerTags : selectedStandardCategories;

      if (inputMode === 'file') {
        if (!file) {
          throw new Error("Please select a document file (.docx, .txt, or .pdf) to upload.");
        }

        const formData = new FormData();
        formData.append('file', file);
        formData.append('model', model);
        formData.append('style', style);
        if (activeCategories.length > 0) {
          activeCategories.forEach((cat) => formData.append('categories', cat));
        } else {
          formData.append('categories', '');
        }
        if (model === 'gliner') {
          if (activeCategories.length > 0) {
            activeCategories.forEach((lbl) => formData.append('gliner_labels', lbl));
          } else {
            formData.append('gliner_labels', '');
          }
        }

        const res = await fetch('/api/obfuscate/file', {
          method: 'POST',
          body: formData,
        });

        if (!res.ok) {
          const errData = await res.json().catch(() => ({}));
          throw new Error(errData.detail || `Server error: ${res.status}`);
        }

        const data = await res.json();
        setResult(data);
      } else {
        if (!text.trim()) {
          throw new Error("Please enter some text to obfuscate.");
        }

        const res = await fetch('/api/obfuscate/text', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            text: text,
            model: model,
            style: style,
            categories: activeCategories,
            gliner_labels: model === 'gliner' ? activeCategories : undefined,
          }),
        });

        if (!res.ok) {
          const errData = await res.json().catch(() => ({}));
          throw new Error(errData.detail || `Server error: ${res.status}`);
        }

        const data = await res.json();
        setResult(data);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (content, setFn) => {
    navigator.clipboard.writeText(content);
    setFn(true);
    setTimeout(() => setFn(false), 2000);
  };

  const getFileIcon = (filename) => {
    if (!filename) return <File className="w-7 h-7 text-slate-400" />;
    const ext = filename.substring(filename.lastIndexOf('.')).toLowerCase();
    if (ext === '.pdf') return <FileText className="w-7 h-7 text-rose-400" />;
    if (ext === '.docx') return <FileSpreadsheet className="w-7 h-7 text-blue-400" />;
    return <FileCode className="w-7 h-7 text-emerald-400" />;
  };

  const renderHighlightedAnonymizedText = useMemo(() => {
    if (!result || !result.obfuscated_text) return null;

    const replacements = result.replacements || {};
    const replacementValues = Array.from(new Set(Object.values(replacements))).filter(v => v && v.length > 0);

    if (replacementValues.length === 0) {
      return result.obfuscated_text;
    }

    // Escape regex characters and create match pattern sorted by length descending
    const sortedValues = [...replacementValues].sort((a, b) => b.length - a.length);
    const escaped = sortedValues.map(v => v.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    const regex = new RegExp(`(${escaped.join('|')})`, 'g');

    const parts = result.obfuscated_text.split(regex);

    return parts.map((part, index) => {
      if (sortedValues.includes(part)) {
        return (
          <mark
            key={index}
            className="inline-block px-1.5 py-0.5 mx-0.5 rounded-md font-semibold text-xs bg-indigo-500/25 text-indigo-300 border border-indigo-500/40 shadow-xs"
            title="Replaced sensitive entity"
          >
            {part}
          </mark>
        );
      }
      return <span key={index}>{part}</span>;
    });
  }, [result]);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col items-center py-6 px-4 sm:px-6 lg:px-8">
      {/* Top Header */}
      <header className="max-w-5xl w-full text-center mb-6">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 text-xs font-medium mb-2">
          <Shield className="w-3.5 h-3.5" />
          <span>Text & Document Obfuscation Studio</span>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight bg-linear-to-r from-white via-slate-200 to-slate-400 bg-clip-text text-transparent">
          Sensitive Data Obfuscation & NER Anonymization
        </h1>
        <p className="mt-1.5 text-xs sm:text-sm text-slate-400 max-w-xl mx-auto">
          Detect and replace sensitive entities in Word (.docx), PDF (.pdf), and raw text documents while strictly preserving layout and typography.
        </p>
      </header>

      {/* Main Container */}
      <main className="max-w-5xl w-full space-y-5">
        {/* Step 1: Input & Configuration Card */}
        <section className="bg-slate-900/80 border border-slate-800/90 rounded-2xl p-5 shadow-xl backdrop-blur-sm">
          {/* Header & Mode Switcher */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-800 gap-3">
            <div className="flex items-center gap-2">
              <span className="flex items-center justify-center w-6 h-6 rounded-full bg-indigo-600 text-xs font-bold text-white">1</span>
              <h2 className="text-base font-semibold text-slate-200">Input & Configuration</h2>
            </div>
            {/* Segmented Mode Control */}
            <div className="flex bg-slate-800/90 rounded-lg p-1 border border-slate-700/60 self-start sm:self-auto">
              <button
                type="button"
                onClick={() => setInputMode('text')}
                className={`px-3 py-1 rounded-md text-xs font-medium transition-all ${inputMode === 'text' ? 'bg-indigo-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
                  }`}
              >
                Direct Text
              </button>
              <button
                type="button"
                onClick={() => setInputMode('file')}
                className={`px-3 py-1 rounded-md text-xs font-medium transition-all ${inputMode === 'file' ? 'bg-indigo-600 text-white shadow-sm' : 'text-slate-400 hover:text-slate-200'
                  }`}
              >
                Document (.docx, .pdf, .txt)
              </button>
            </div>
          </div>

          {/* Input Area */}
          <div className="mt-4">
            {inputMode === 'file' ? (
              <div
                onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
                onDragLeave={() => setDragOver(false)}
                onDrop={handleFileDrop}
                onClick={() => document.getElementById('file-upload-input').click()}
                className={`border-2 border-dashed rounded-xl p-6 text-center transition-all cursor-pointer ${dragOver
                  ? 'border-indigo-500 bg-indigo-500/10'
                  : file
                    ? 'border-emerald-500/40 bg-emerald-500/5'
                    : 'border-slate-700/60 hover:border-slate-600 hover:bg-slate-800/40'
                  }`}
              >
                <input
                  id="file-upload-input"
                  type="file"
                  className="hidden"
                  accept=".docx,.txt,.pdf"
                  onChange={(e) => e.target.files && validateAndSetFile(e.target.files[0])}
                />
                <div className="flex flex-col items-center justify-center gap-2">
                  {file ? (
                    <>
                      {getFileIcon(file.name)}
                      <div>
                        <p className="text-sm font-semibold text-emerald-400">{file.name}</p>
                        <p className="text-xs text-slate-400">{(file.size / 1024).toFixed(1)} KB • Ready to anonymize</p>
                      </div>
                      <span className="text-xs text-indigo-400 hover:underline">Click to change file</span>
                    </>
                  ) : (
                    <>
                      <div className="w-10 h-10 rounded-full bg-slate-800 flex items-center justify-center text-slate-400">
                        <Upload className="w-5 h-5" />
                      </div>
                      <p className="text-sm font-medium text-slate-300">
                        Drag & drop your document here, or <span className="text-indigo-400 hover:underline">browse files</span>
                      </p>
                      <p className="text-xs text-slate-500">
                        Supports Word (.docx), PDF (.pdf), and Plain Text (.txt)
                      </p>
                    </>
                  )}
                </div>
              </div>
            ) : (
              <div>
                <div className="flex justify-between items-center mb-1.5">
                  <label className="text-xs font-medium text-slate-400">Original Text</label>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => setText(SAMPLE_TEXTS.en)}
                      className="text-xs text-slate-400 hover:text-indigo-400 underline"
                    >
                      English sample
                    </button>
                    <span className="text-xs text-slate-600">•</span>
                    <button
                      type="button"
                      onClick={() => setText(SAMPLE_TEXTS.ar)}
                      className="text-xs text-slate-400 hover:text-indigo-400 underline"
                    >
                      Arabic sample
                    </button>
                  </div>
                </div>
                <textarea
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  rows={4}
                  dir={model === 'arabic' ? 'rtl' : 'ltr'}
                  placeholder="Enter text containing sensitive names, organizations, or locations..."
                  className="w-full bg-slate-950/60 border border-slate-700/60 rounded-xl p-3 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500 transition-all leading-relaxed"
                />
              </div>
            )}
          </div>

          {/* Quick Settings Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-4 pt-4 border-t border-slate-800">
            {/* Model */}
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">
                NER Model
              </label>
              <select
                value={model}
                onChange={(e) => handleModelChange(e.target.value)}
                className="w-full bg-slate-950/80 border border-slate-700/70 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                <option value="bert">BERT Base NER (English - PER, ORG, LOC, MISC)</option>
                <option value="arabic">Arabic NER (OmarMaqousi - Arabic)</option>
                <option value="gliner">GLiNER Multi v2.1 (Zero-Shot Multilingual)</option>
              </select>
            </div>

            {/* Replacement Style */}
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">
                Replacement Style
              </label>
              <select
                value={style}
                onChange={(e) => setStyle(e.target.value)}
                className="w-full bg-slate-950/80 border border-slate-700/70 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                <option value="fake">Smart Synthetic Data (Faker)</option>
                <option value="stars">Asterisks (*****)</option>
                <option value="entity_type">Entity Tag ([PER], [ORG])</option>
                <option value="redacted">Redacted Tag ([REDACTED])</option>
              </select>
            </div>
          </div>

          {/* Active Categories / Labels Selector */}
          <div className="mt-4 pt-3 border-t border-slate-800">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-medium text-slate-300 flex items-center gap-1.5">
                <Tag className="w-3.5 h-3.5 text-indigo-400" />
                {model === 'gliner' ? 'Zero-Shot Labels to Detect' : 'Categories to Obfuscate'}
              </span>
              <span className="text-[11px] text-slate-500">
                {model === 'gliner'
                  ? 'Add or remove any custom label'
                  : 'Only active categories will be replaced'}
              </span>
            </div>

            {model === 'gliner' ? (
              <div>
                <div className="flex flex-wrap gap-1.5 mb-2.5">
                  {glinerTags.map((tag) => (
                    <span
                      key={tag}
                      className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-semibold bg-indigo-600/25 border border-indigo-500/40 text-indigo-200"
                    >
                      {tag}
                      <button
                        type="button"
                        onClick={() => removeGlinerTag(tag)}
                        className="hover:text-rose-400 transition-colors"
                        title="Remove label"
                      >
                        <X className="w-3 h-3" />
                      </button>
                    </span>
                  ))}
                  {glinerTags.length === 0 && (
                    <span className="text-xs text-amber-400/90 py-1">
                      No labels selected (no entities will be obfuscated).
                    </span>
                  )}
                </div>

                {/* Add Custom Tag */}
                <div className="flex items-center gap-2 max-w-md">
                  <input
                    type="text"
                    value={newTagInput}
                    onChange={(e) => setNewTagInput(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault();
                        addGlinerTag(newTagInput);
                      }
                    }}
                    placeholder="Type custom label (e.g. phone, email, date) and press Enter"
                    className="w-full bg-slate-950/80 border border-slate-700/60 rounded-lg px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                  <button
                    type="button"
                    onClick={() => addGlinerTag(newTagInput)}
                    className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 flex items-center gap-1 shrink-0"
                  >
                    <Plus className="w-3.5 h-3.5" /> Add
                  </button>
                </div>
              </div>
            ) : (
              <div className="flex flex-wrap items-center gap-2">
                {(DEFAULT_STANDARD_CATEGORIES[model] || ["PER", "ORG", "LOC"]).map((cat) => {
                  const active = selectedStandardCategories.includes(cat);
                  return (
                    <button
                      key={cat}
                      type="button"
                      onClick={() => toggleStandardCategory(cat)}
                      className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all border flex items-center gap-1.5 ${active
                        ? 'bg-indigo-600/30 border-indigo-500 text-indigo-200 shadow-sm'
                        : 'bg-slate-950/60 border-slate-800 text-slate-400 hover:border-slate-700'
                        }`}
                    >
                      {active ? (
                        <Check className="w-3 h-3 text-indigo-400" />
                      ) : (
                        <span className="w-3 h-3 rounded-full border border-slate-600" />
                      )}
                      <span>{cat}</span>
                    </button>
                  );
                })}
                {selectedStandardCategories.length === 0 && (
                  <span className="text-xs text-amber-400/90 py-1">
                    All categories deactivated (text will remain untouched).
                  </span>
                )}
              </div>
            )}
          </div>

          {/* Primary Action Button */}
          <div className="mt-5 pt-4 border-t border-slate-800 flex items-center justify-between">
            <span className="text-xs text-slate-500">
              {inputMode === 'file' && file ? `Selected file: ${file.name}` : ''}
            </span>
            <button
              type="button"
              disabled={loading || (inputMode === 'file' && !file)}
              onClick={handleProcess}
              className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-xl font-semibold text-xs sm:text-sm text-white shadow-lg transition-all ${loading || (inputMode === 'file' && !file)
                ? 'bg-indigo-600/50 cursor-not-allowed text-slate-300'
                : 'bg-indigo-600 hover:bg-indigo-500 active:scale-[0.98] shadow-indigo-600/25'
                }`}
            >
              {loading ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Processing NER & Anonymization...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  <span>Anonymize {inputMode === 'file' ? 'Document' : 'Text'}</span>
                </>
              )}
            </button>
          </div>

          {error && (
            <div className="mt-3 p-3 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-300 text-xs flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0 text-rose-400" />
              <span>{error}</span>
            </div>
          )}
        </section>

        {/* Step 2: Results Section */}
        {result && (
          <section className="bg-slate-900/80 border border-slate-800/90 rounded-2xl p-5 shadow-xl backdrop-blur-sm animate-in fade-in duration-300 space-y-4">
            {/* Results Header */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-800 gap-3">
              <div>
                <h2 className="text-base font-semibold text-slate-200 flex items-center gap-2">
                  <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                  <span>Obfuscation Completed</span>
                </h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Detected <span className="font-semibold text-indigo-400">{result.entities?.length || 0}</span> sensitive entities using <span className="font-mono text-slate-300">{result.model}</span>.
                </p>
              </div>

              {/* Download Reconstructed Document */}
              {result.download_url && (
                <a
                  href={result.download_url}
                  download={result.download_filename || result.filename}
                  className="inline-flex items-center justify-center gap-2 px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-medium text-xs shadow-lg shadow-emerald-600/20 transition-all active:scale-[0.98]"
                >
                  <Download className="w-4 h-4" />
                  <span>Download Formatted Document ({result.file_extension})</span>
                </a>
              )}
            </div>

            {/* Replacements Mapping Table (Shows each word and what it was replaced with) */}
            {result.entities && result.entities.length > 0 && (
              <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-4">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                    <Table className="w-3.5 h-3.5 text-indigo-400" />
                    Entity Replacements Mapping ({result.entities.length})
                  </span>
                  <button
                    type="button"
                    onClick={() => setShowJsonInspector(!showJsonInspector)}
                    className="text-[11px] text-slate-400 hover:text-indigo-400 flex items-center gap-1"
                  >
                    <span>{showJsonInspector ? 'Hide Raw JSON' : 'Show Raw JSON'}</span>
                    {showJsonInspector ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                  </button>
                </div>

                {/* Replacement Table */}
                <div className="overflow-x-auto max-h-56 overflow-y-auto">
                  <table className="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr className="border-b border-slate-800 text-slate-400 font-medium bg-slate-900/60">
                        <th className="py-2 px-3">Original Entity</th>
                        <th className="py-2 px-3">Category</th>
                        <th className="py-2 px-3">Confidence</th>
                        <th className="py-2 px-3">Replaced With</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60">
                      {result.entities.map((ent, idx) => (
                        <tr key={idx} className="hover:bg-slate-900/40 transition-colors">
                          <td className="py-2 px-3 font-medium text-slate-200">
                            {ent.text}
                          </td>
                          <td className="py-2 px-3">
                            <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                              {ent.label}
                            </span>
                          </td>
                          <td className="py-2 px-3 text-slate-400 font-mono text-[11px]">
                            {(ent.score * 100).toFixed(0)}%
                          </td>
                          <td className="py-2 px-3">
                            <div className="inline-flex items-center gap-1.5 font-semibold text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
                              <span>{ent.replacement || result.replacements?.[ent.text] || '*****'}</span>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {/* Optional Raw JSON Inspector */}
                {showJsonInspector && (
                  <div className="mt-3 relative pt-3 border-t border-slate-800">
                    <button
                      type="button"
                      onClick={() => copyToClipboard(JSON.stringify(result.entities, null, 2), setCopiedJson)}
                      className="absolute top-4 right-2 inline-flex items-center gap-1 px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-[11px] text-slate-300 border border-slate-700"
                    >
                      {copiedJson ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                      {copiedJson ? 'Copied' : 'Copy JSON'}
                    </button>
                    <pre className="text-xs bg-slate-950 border border-slate-800 rounded-lg p-3 text-emerald-400 font-mono overflow-x-auto max-h-48 leading-relaxed">
                      {JSON.stringify(result.entities, null, 2)}
                    </pre>
                  </div>
                )}
              </div>
            )}

            {/* Side-by-Side Comparison with Identical Typography & Sensitive Highlighting */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Original Document / Text Box */}
              <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4 flex flex-col">
                <div className="flex items-center justify-between text-xs text-slate-400 font-medium mb-2.5 border-b border-slate-800/80 pb-2">
                  <span>Original Document / Text</span>
                </div>
                <div
                  className="text-sm text-slate-200 max-h-80 overflow-y-auto whitespace-pre-wrap leading-relaxed flex-1"
                  dir={result.model === 'arabic' ? 'rtl' : 'ltr'}
                >
                  {result.original_text}
                </div>
              </div>

              {/* Anonymized Text Box */}
              <div className="bg-slate-950/70 border border-indigo-900/40 rounded-xl p-4 flex flex-col relative">
                <div className="flex items-center justify-between text-xs text-indigo-300 font-medium mb-2.5 border-b border-slate-800/80 pb-2">
                  <span className="flex items-center gap-1">
                    <Shield className="w-3.5 h-3.5 text-indigo-400" />
                    <span>Anonymized Text</span>
                  </span>
                  <button
                    type="button"
                    onClick={() => copyToClipboard(result.obfuscated_text, setCopiedText)}
                    className="inline-flex items-center gap-1 text-[11px] text-slate-400 hover:text-slate-200 transition-colors"
                  >
                    {copiedText ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                    <span>{copiedText ? 'Copied' : 'Copy Text'}</span>
                  </button>
                </div>
                <div
                  className="text-sm text-slate-200 max-h-80 overflow-y-auto whitespace-pre-wrap leading-relaxed flex-1"
                  dir={result.model === 'arabic' ? 'rtl' : 'ltr'}
                >
                  {renderHighlightedAnonymizedText}
                </div>
              </div>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
