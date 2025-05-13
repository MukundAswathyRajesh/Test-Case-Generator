import { Component } from '@angular/core';
import { Subscription } from 'rxjs/internal/Subscription';
import { ScenarioService } from 'src/app/core/scenario.service';

@Component({
  selector: 'app-scenario-input',
  templateUrl: './scenario-input.component.html',
  styleUrls: ['./scenario-input.component.css']
})
export class ScenarioInputComponent {
  ac: string = '';
  context: string = '';
  inputText: string="";
  isGenerating: boolean = false;
  private progressSubscrption!: Subscription;

  constructor(private scenarioService: ScenarioService) {}
  ngOnInit(): void {
    // Subscribe to the text observable.
     this.progressSubscrption = this.scenarioService.progress$.subscribe((progress) => {
      this.isGenerating=progress;});
  }
  async onSubmit(): Promise<void> {
    if (this.validateInput()) {
      this.updateModel();
      this.isGenerating = true;
      let input=this.inputText;
      let context=this.context;
      await this.scenarioService.requestScenarioGeneration('initial',input, context);
      this.inputText = '';
    } else {
      //Inform the user that the input is invalid.
  }
}
onAbort(): void {
this.scenarioService.abortGeneration();
this.isGenerating = false;
}


  validateInput(): boolean {
    // TODO: Validate that the Acceptance Criteria is provided and that the optional context is valid.
    return true;
  }

  resetForm(): void {
    // TODO: Clear form fields and reset the model.
    this.ac = '';
    this.context = '';
    this.inputText = '';
  }

  updateModel(): void {
    // TODO: Update the component's model with the current form values.
  }
}
