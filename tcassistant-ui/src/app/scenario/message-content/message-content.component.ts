import { Component, Input, SecurityContext } from '@angular/core';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { MarkdownService } from 'ngx-markdown';

interface MessagePart {
  type: 'text' | 'code';
  content: string;
}

@Component({
  selector: 'app-message-content',
  templateUrl: './message-content.component.html',
  styleUrls: ['./message-content.component.css']
})
export class MessageContentComponent {
  @Input() content: string = '';
  @Input() messageClass: string = '';

  parsedContent: MessagePart[] = [];
  copiedIndex: number = -1;

  constructor(private sanitizer: DomSanitizer,private markdownService: MarkdownService) {}

  ngOnChanges() {
    this.parseContent();
  }

  parseContent() {
    const parts: MessagePart[] = [];
    const regex = /<BDD>([\s\S]*?)<BDD END>/g;
    let lastIndex = 0;
    let match;

    while ((match = regex.exec(this.content)) !== null) {
      // Add text before code block
      if (match.index > lastIndex) {
        const textContent = this.content.substring(lastIndex, match.index);
        if (textContent.trim()) {
          parts.push({ type: 'text', content: textContent });
        }
      }

      // Add code block
      parts.push({ type: 'code', content: match[1].trim() });
      lastIndex = regex.lastIndex;
    }

    // Check for unclosed <BDD> tag
    const unclosedTagIndex = this.content.indexOf('<BDD>', lastIndex);
    if (unclosedTagIndex !== -1) {
      // Add text before unclosed tag
      if (unclosedTagIndex > lastIndex) {
        const textContent = this.content.substring(lastIndex, unclosedTagIndex);
        if (textContent.trim()) {
          parts.push({ type: 'text', content: textContent });
        }
      }

      // Add everything after <BDD> as code
      const codeContent = this.content.substring(unclosedTagIndex + 5); // 5 is length of '<BDD>'
      parts.push({ type: 'code', content: codeContent.trim() });
    } else {
      // Add remaining text after last code block (no unclosed tag)
      if (lastIndex < this.content.length) {
        const textContent = this.content.substring(lastIndex);
        if (textContent.trim()) {
          parts.push({ type: 'text', content: textContent });
        }
      }
    }

    // If no code blocks found, treat entire content as text
    if (parts.length === 0) {
      parts.push({ type: 'text', content: this.content });
    }

    this.parsedContent = parts;
  }

  getHtmlText(inp:string): SafeHtml {
  
  let htmlText="";
  let parsedText=this.markdownService.parse(inp);
    if(typeof parsedText=="string")
      htmlText = parsedText
    else
      parsedText.then(value=>htmlText=value);
  return this.getSafeHtml(htmlText);
}

  getSafeHtml(content: string): SafeHtml {
    return this.sanitizer.sanitize(SecurityContext.HTML, content) || '';
  }

  copyCode(code: string, index: number) {
    navigator.clipboard.writeText(code).then(() => {
      this.copiedIndex = index;
      setTimeout(() => {
        this.copiedIndex = -1;
      }, 2000);
    }).catch(err => {
      console.error('Failed to copy code: ', err);
    });
  }
}