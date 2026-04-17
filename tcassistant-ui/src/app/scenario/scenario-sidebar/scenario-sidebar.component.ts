import { Component } from '@angular/core';
import { Observable } from 'rxjs';
import { ScenarioService } from 'src/app/core/scenario.service';
import { SourceService } from 'src/app/core/source.service';
import { StorageService } from 'src/app/core/storage.service';
import {TC_TYPES} from 'src/app/shared/constants';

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
  selectedType: string = 'api';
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
    jira_url: '',
    updates: '',
    test_data: '',
    output_mode: 'ADO'
  };
  constructor(private scenarioService: ScenarioService,private sourceService:SourceService) { 
    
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
