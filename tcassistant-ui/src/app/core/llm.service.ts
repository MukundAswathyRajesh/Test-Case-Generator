import { Injectable } from '@angular/core';
import { map, Observable, of, tap } from 'rxjs';
import { HttpClient } from '@angular/common/http';
import { environment } from 'src/environments/environment';

@Injectable({
  providedIn: 'root'
})
export class LlmService {
  // readonly api_root = 'http://10.40.36.150:8000/';
  readonly api_root = environment.api_root;
  abortController: AbortController | null;
  constructor(private http: HttpClient) {   
    this.abortController = null; 
   }

  generateScenarios(ac: string, family: string,area:string, type:string): Observable<any> {
    this.abortController = new AbortController();
    var sourceIds:string[]=[]
    if(type=='api')
      sourceIds=['BDD-Feature-Files','MC-Documentation']
    else if (type=='functional')
      sourceIds=['MC-Documentation']
      // var sourceIds='BDD-Feature-Files'
    const body = { question:ac,testCaseType:type,area:area,platform:family,sources:sourceIds};      
    return this.getStreamPost(this.api_root+'generate', body);
    
  }
  getStreamPost(url: string, postData: any): Observable<any> {
    const data=JSON.stringify(postData);
    return new Observable<any>(observer => {
      fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: data,
        signal: this.abortController?.signal
      })
        .then(response => {
          if (!response.body) {
            throw new Error('ReadableStream not supported in this browser.');
          }
          const reader = response.body.getReader();
          const decoder = new TextDecoder();
          let buffer = '';
          const readChunk = (): void => {
            reader.read().then(({ done, value }) => {              
              buffer = decoder.decode(value, { stream: true });
              if (done) {
                // Process any remaining buffered text.
                if (buffer.trim().length) {
                  try {
                    observer.next(buffer);
                  } catch (e) {
                    observer.error('Error parsing final chunk: ' + e);
                  }                  
                }
                observer.complete();
                return;
              }
              // Decode the current chunk and append to buffer.
              observer.next(buffer);
              readChunk();
            }).catch(error => {
              observer.error(error);
            });
          };

          readChunk();
        })
        .catch(error => {
          observer.error(error);
        });
    });
  }

  abortGeneration(): void {
    if(this.abortController) {
      try {
        this.abortController.abort("Request aborted by user."); 
      } catch (error: any) {
        if (error.name !== 'AbortError') {
          console.error('Unexpected error during abort:', error);
        } else {
          console.log('Generation aborted by user.');
        }
      }
    this.abortController = null;
    }
  }
  regenerateScenarios(ac: string, context?: string): Observable<any[]> {
    // TODO: Request an alternative set of test scenarios from the LLM.
    return of([]);
  }

  generateMoreScenarios(ac: string, context?: string): Observable<any[]> {
    // TODO: Retrieve additional test scenarios to supplement the existing ones.
    return of([]);
  }

  getSourcesForScenario(scenarioId: string): Observable<any[]> {
    // TODO: Obtain source details for the specified scenario.
    return of([]);
  }
}
