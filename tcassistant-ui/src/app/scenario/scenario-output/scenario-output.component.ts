import { Component,AfterViewChecked, ElementRef, ViewChild } from '@angular/core';
import { Subscription } from 'rxjs/internal/Subscription';
import { MarkdownService } from 'ngx-markdown';
import { ScenarioService } from 'src/app/core/scenario.service';
import { ChatMessage } from 'src/app/models/chatmessage-model';
import { MessageType } from 'src/app/models/messagetype-enum';
import {TC_TYPES} from 'src/app/shared/constants';

@Component({
  selector: 'app-scenario-output',
  templateUrl: './scenario-output.component.html',
  styleUrls: ['./scenario-output.component.css']
})



export class ScenarioOutputComponent {
  MessageType = MessageType; 
  private chatSubscription!: Subscription;
  private progressSubscrption!: Subscription;
  private typeSubscrption!: Subscription;
  isLoading: boolean = false;
  messages: ChatMessage[]=[];
  welcomeText: string = "";
  htmlText: string = "";
  @ViewChild('scrollBottom') private scrollBottom!: ElementRef;
constructor(private scenarioService: ScenarioService,private markdownService: MarkdownService) {}
ngOnInit(): void {
  // Subscribe to the text observable.
  this.chatSubscription = this.scenarioService.text$.subscribe(updatedText => {  
    let parsedText=this.markdownService.parse(updatedText);
    if(typeof parsedText=="string")
      this.htmlText = parsedText
    else
      parsedText.then(value=>this.htmlText=value);

  }
   );
   this.progressSubscrption = this.scenarioService.progress$.subscribe((progress) => {
    this.messages=this.scenarioService.messages;
    this.setLoadingState(progress);});
   this.typeSubscrption = this.scenarioService.type$.subscribe((type) => {
    this.setWelcomeText(type);});
    
    this.scrollToBottom();
}

ngOnDestroy(): void {
  // Unsubscribe to prevent memory leaks.
  if (this.chatSubscription) {
    this.chatSubscription.unsubscribe();
  } 
  if (this.progressSubscrption) {
    this.progressSubscrption.unsubscribe();
  }
  if (this.typeSubscrption) {
    this.typeSubscrption.unsubscribe();
  }
}

ngAfterViewChecked() {        
  this.scrollToBottom();        
 } 

 scrollToBottom(): void {
     try {
         this.scrollBottom.nativeElement.scrollTop = this.scrollBottom.nativeElement.scrollHeight;
     } catch(err) { }
 }
getHtmlText(inp:string): string|Promise<string> {
  let htmlText = this.markdownService.parse(inp);
  let parsedText=this.markdownService.parse(inp);
    if(typeof parsedText=="string")
      htmlText = parsedText
    else
      parsedText.then(value=>this.htmlText=value);
  return htmlText;
}

displayScenarios(scenarios: any[]): void {
  // TODO: Render a list of scenario cards or items in the view.
}

onRegenerate(): void {
  // TODO: Invoke ScenarioService to regenerate test scenarios.
}

onGenerateMore(): void {
  // TODO: Request additional test scenarios from ScenarioService.
}

setLoadingState(isLoading: boolean): void {
  // TODO: Manage UI loading state (e.g., show/hide a spinner).
  this.isLoading = isLoading;
}
setWelcomeText(type: string): void {
  // TODO: Manage UI loading state (e.g., show/hide a spinner).
	this.welcomeText= TC_TYPES[type as keyof typeof TC_TYPES].welcomeText;
}

viewScenarioDetails(scenarioId: string): void {
  // TODO: Navigate to the ScenarioDetailsComponent to display detailed info and sources.
}
}
