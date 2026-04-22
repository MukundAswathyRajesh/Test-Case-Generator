import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable, of, tap } from 'rxjs';
import { LlmService } from './llm.service'; // Adjust the path as necessary
import { ChatMessage } from '../models/chatmessage-model';
import { MessageType } from '../models/messagetype-enum';
import { TC_TYPES } from 'src/app/shared/constants';
// import { ScenarioOutputComponent } from '../scenario/scenario-output/scenario-output.component';

@Injectable({
  providedIn: 'root'
})
export class ScenarioService {
  constructor(private llmService: LlmService) {}
  private messageObs = new BehaviorSubject<string>("");
  text$= this.messageObs.asObservable();
  private progressObs = new BehaviorSubject<boolean>(false);
  progress$= this.progressObs.asObservable();
  
  private typeObs = new BehaviorSubject<string>("api");
  type$= this.typeObs.asObservable();

  messages:ChatMessage[]=[];
  sources:string[]=[];
  family:string="";
  area:string="";
  processInput(ac: string, context?: string): any {
    // TODO: Preprocess and validate the provided Acceptance Criteria and optional context.
    // Return an InputData object.
    return {};
  }

async requestScenarioGeneration(
  mode: 'initial' | 'regenerate' | 'more',
  ac: string,
  context?: string
) {
  switch (mode) {
    case 'initial':
      this.messageObs.next("");
      try {
        this.messages.push(new ChatMessage(ac,MessageType.UserMessage));        
        this.progressObs.next(true);
        const scenarioStream = this.llmService.generateScenarios(ac, this.family, this.area, this.typeObs.getValue());
        await scenarioStream.subscribe({next:(chunk: any) => {
          // Append each chunk as it arrives.
          this.messageObs.next(this.messageObs.value + chunk);
        },
      complete:() => {
        this.messages.push(new ChatMessage(this.messageObs.getValue(),MessageType.ScenarioList));
        this.progressObs.next(false);
      } ,
      error:() => {
        if (this.messages.length > 0) {
          this.messages.push(new ChatMessage(this.messageObs.getValue(),MessageType.ScenarioList));
        }
        else
          this.messages.push(new ChatMessage('Could not connect to Chatbot. Please try again later.',MessageType.Error));
        this.progressObs.next(false);
      } });
    }
      catch (error) {
        console.error('Error streaming from Ollama API:', error);
      }
      console.log('Scenario generation completed.');
      break;
    case 'regenerate':
      await this.llmService.regenerateScenarios(ac, context);
      break;
    case 'more':
      await this.llmService.generateMoreScenarios(ac, context);
      break;
    default:
      break;
  }
}

  
  abortGeneration(): void {
    this.progressObs.next(false);
    this.llmService.abortGeneration();
  }

  addMessage(message: ChatMessage): void {
  this.messages.push(message);
}

setProgress(value: boolean): void {
  this.progressObs.next(value);
}

  mergeScenarios(existingScenarios: any[], additionalScenarios: any[]): any[] {
    // TODO: Merge new scenarios with existing ones, removing duplicates if necessary.
    return [...existingScenarios, ...additionalScenarios];
  }

  getScenarioById(scenarioId: string): any {
    // TODO: Retrieve a scenario by its unique identifier from a local cache or backend.
    return {};
  }
  setFamily(family: string): void {
    this.family = family;
  }
  setArea(area: string): void {
    this.area = area;
  }
  setType(type:string):void{
    this.typeObs.next(type);
  }
}
