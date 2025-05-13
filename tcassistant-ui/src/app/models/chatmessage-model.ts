import { MessageType } from "./messagetype-enum";

export class ChatMessage {
    id: number;
    content: string;
    timestamp: Date;
    sources: string[];
    isLoading: boolean;
    type: MessageType;
    constructor(
      content: string,
        type: MessageType
    ) {
        this.id = 0;// Assign a unique ID if needed
        this.content = content;
        this.timestamp = new Date();
        this.sources = [];
        this.isLoading = true;
        this.type = type;
    }

    setContent(content: string): void {
        this.content = content;
        this.isLoading = false;
    }
  }