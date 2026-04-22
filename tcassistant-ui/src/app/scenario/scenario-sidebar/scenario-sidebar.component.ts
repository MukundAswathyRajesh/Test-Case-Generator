import { Component } from '@angular/core';
import { Observable } from 'rxjs';
import { ScenarioService } from 'src/app/core/scenario.service';
import { SourceService } from 'src/app/core/source.service';
import { StorageService } from 'src/app/core/storage.service';
import {TC_TYPES} from 'src/app/shared/constants';
import { GeneratorService } from 'src/app/core/generator.service';
import { ChatMessage} from 'src/app/models/chatmessage-model';
import { MessageType } from 'src/app/models/messagetype-enum';

@Component({
  selector: 'app-scenario-sidebar',
  templateUrl: './scenario-sidebar.component.html',
  styleUrls: ['./scenario-sidebar.component.css']
})
export class ScenarioSidebarComponent {
  tcTypes=TC_TYPES;
  // areas=["Policies-App","Policies-Compliance","Policies-Enrollment","Others"];
  // families=["Android","Apple","Windows","macOS","Linux","ChromeOS"];
  areas$ :Observable<any>;
  platforms$:Observable<any>;
  sources$:Observable<any>;
  selectedType: string = 'generator';
  isDisabled=true;
  formData: any = {
  feature_name: '',
  feature_type: '',
  feature_description: '',

  user_type: '',
  platform: '',
  device_state: '',
  deployment_type: '',

  scenario: '',
  additional_context: '',

  jira: {
    ticket_url: '',
    updates: ''
  },

  test_data: '',
  output_mode: '',

  metadata: {
    source: 'ui',
    timestamp: ''
  }
};
  constructor(private scenarioService: ScenarioService,private sourceService:SourceService,private generatorService: GeneratorService) { 
    
    this.areas$=this.sourceService.fetchAreas();
    this.platforms$=this.sourceService.fetchPlatforms();
    this.sources$=this.sourceService.fetchSources();
  }
  selectedCheckboxes: string[] = [];
  toggleCheckbox(source: string, event: Event) {
    const checked = (event.target as HTMLInputElement).checked;
    if (checked) {
      this.selectedCheckboxes.push(source);
    } else {
      this.selectedCheckboxes = this.selectedCheckboxes.filter(id => id !== source);
    }
  }
  ngOnInit(): void {
    // this.getSavedScenarios();
  }
  selectType(type:string): void {
    this.selectedType = type;
    this.scenarioService.setType(type);
  }
  setArea(event:Event): void {
    this.scenarioService.area = (event.target as HTMLSelectElement).value;;
  }
  setFamily(event:Event): void {
    this.scenarioService.family = (event.target as HTMLSelectElement).value;
  }
  get values() {
    return Object.values(this.tcTypes);
  }
  

  generateTestCases(): void {
  const payload = {
    ...this.formData,
    metadata: {
      ...this.formData.metadata,
      source: 'ui',
      timestamp: new Date().toISOString()
    }
  };

  console.log('Sending payload to backend:', payload);

  this.scenarioService.setType('generator');
  this.scenarioService.setProgress(true);

  this.generatorService.sendGeneratorInput(payload).subscribe({
    next: (response) => {
      const generatedText =
        response?.generated_text ||
        response?.message ||
        'No test cases were generated.';

      this.scenarioService.addMessage(
        new ChatMessage(generatedText, MessageType.ScenarioList)
      );
      this.scenarioService.setProgress(false);
    },
    error: (error) => {
      const errorMessage =
        error?.error?.message ||
        'Failed to send input to backend';

      this.scenarioService.addMessage(
        new ChatMessage(errorMessage, MessageType.Error)
      );
      this.scenarioService.setProgress(false);
    }
  });
}
  isFormValid(): boolean {
  return Object.values(this.formData).some(value => {
    return value && value.toString().trim() !== '';
  });
}
  getSavedScenarios(): void {
    // TODO: Fetch saved scenarios from StorageService and update the view.
  }

  onSelectScenario(scenarioId: string): void {
    // TODO: Navigate to ScenarioDetailsComponent for the selected scenario.
  }

  removeSavedScenario(scenarioId: string): void {
    // TODO: Delete the scenario from storage using StorageService.
  }

  refreshSavedList(): void {
    // TODO: Reload the list of saved scenarios (after deletion or update).
  }
}
