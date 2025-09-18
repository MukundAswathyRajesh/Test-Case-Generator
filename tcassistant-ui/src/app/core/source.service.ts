import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable, of } from 'rxjs';
import { environment } from 'src/environments/environment';

@Injectable({
  providedIn: 'root'
})
export class SourceService {
  readonly api_root = environment.api_root;
  sourceList: Observable<any[]>|null=null;
  areaList: Observable<any[]>|null=null;
  platformsList: Observable<any[]>|null=null;
  constructor(private http: HttpClient) { 
    if (this.sourceList==null)
      this.fetchSources()
    if (this.areaList==null)
      this.fetchAreas()
    if (this.platformsList==null)
      this.fetchPlatforms()
    }
  
  fetchSources() {
    return this.http.get<string[]>(this.api_root+'sources');
  }
  fetchAreas(){
    return this.http.get<string[]>(this.api_root+'areas');

  }
  fetchPlatforms(){
    return this.http.get<string[]>(this.api_root+'platforms');

  }
  fetchSourcesForScenario(scenarioId: string): Observable<any[]> {
    // TODO: Retrieve and return source details for the given scenario.
    return of([]);
  }

  formatSources(rawSources: any): any[] {
    // TODO: Convert raw source data into a structured format for display.
    return [];
  }

  getSourceById(sourceId: string): any {
    // TODO: Retrieve detailed information for a specific source.
    return {};
  }
}
