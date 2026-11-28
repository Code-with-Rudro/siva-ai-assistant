import React, { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeHighlight from "rehype-highlight";
import "highlight.js/styles/github-dark.css";

function extractCodeText(node) {
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(extractCodeText).join("");
  if (React.isValidElement(node)) return extractCodeText(node.props.children);
  return "";
}

function CodeBlock({ children, className }) {
  const [copied, setCopied] = useState(false);
  const language = className?.match(/language-([\w+#.-]+)/)?.[1] || "code";
  const code = extractCodeText(children).replace(/\n$/, "");
  const copyCode = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch (error) {
      console.error("Copy failed:", error);
    }
  };
  return (
    <div className="code-card">
      <div className="code-card-header">
        <div className="code-card-language"><span className="code-dots"><i /><i /><i /></span>{language}</div>
        <button type="button" onClick={copyCode} className="code-copy">{copied ? "✓ Copied" : "Copy code"}</button>
      </div>
      <pre><code className={className}>{children}</code></pre>
    </div>
  );
}

export default function MarkdownRenderer({ content = "" }) {
  return (
    <div className="markdown-content min-w-0 max-w-full">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[rehypeHighlight]}
        components={{
          code: ({ children, className, ...props }) => className
            ? <CodeBlock className={className}>{children}</CodeBlock>
            : <code className="inline-code" {...props}>{children}</code>,
          pre: ({ children }) => <>{children}</>,
          a: ({ href, children }) => <a href={href} target="_blank" rel="noopener noreferrer">{children}</a>,
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
