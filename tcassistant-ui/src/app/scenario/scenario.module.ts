import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';

import { ScenarioRoutingModule } from './scenario-routing.module';
import { ScenarioInputComponent } from './scenario-input/scenario-input.component';
import { ScenarioOutputComponent } from './scenario-output/scenario-output.component';
import { ScenarioSidebarComponent } from './scenario-sidebar/scenario-sidebar.component';
import { ScenarioDetailsComponent } from './scenario-details/scenario-details.component';
import { HttpClientModule } from '@angular/common/http';
import { MarkdownModule } from 'ngx-markdown';
import { MessageContentComponent } from './message-content/message-content.component';


@NgModule({
  declarations: [
    ScenarioInputComponent,
    ScenarioOutputComponent,
    ScenarioSidebarComponent,
    ScenarioDetailsComponent,
    MessageContentComponent
  ],
  imports: [
    CommonModule,
    ScenarioRoutingModule,
    FormsModule,
    HttpClientModule,
    MarkdownModule.forRoot()
  ],
  exports:[
    ScenarioSidebarComponent,
    ScenarioDetailsComponent
  ]
})
export class ScenarioModule { }
