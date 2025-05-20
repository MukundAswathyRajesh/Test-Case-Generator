import { Component } from '@angular/core';
import { ScenarioService } from 'src/app/core/scenario.service';
import { StorageService } from 'src/app/core/storage.service';

@Component({
  selector: 'app-scenario-sidebar',
  templateUrl: './scenario-sidebar.component.html',
  styleUrls: ['./scenario-sidebar.component.css']
})
export class ScenarioSidebarComponent {
  // savedScenarios: Scenario[] = [];
  areas=["Policies-App","Policies-Compliance","Policies-Enrollment","Others"];
  families=["Android","Apple","Windows","macOS","Linux","ChromeOS"];
  tcTypes = [
    {
      icon: 'fas fa-wrench',
      name: 'Functionality Test Case',
      description: 'Normal functionality test case'
    },
    {
      icon: 'fas fa-paint-brush',
      name: 'UI Test Case',
      description: 'MobiControl WebConsole UI test cases.'
    },
    {
      icon: 'fas fa-code',
      name: 'API Test Case',
      description: 'Test cases for API endpoints.'
    }
  ];
  selectedType: string = 'Functionality Test Case';

  constructor(private scenarioService: ScenarioService) { }

  ngOnInit(): void {
    // this.getSavedScenarios();
  }
  selectType(type:string): void {
    this.selectedType = type;
    this.scenarioService.type = type;
  }
  setArea(event:Event): void {
    this.scenarioService.area = (event.target as HTMLSelectElement).value;;
  }
  setFamily(event:Event): void {
    this.scenarioService.family = (event.target as HTMLSelectElement).value;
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
