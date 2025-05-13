import { Injectable } from '@angular/core';
import { map, Observable, of, tap } from 'rxjs';
import { HttpClient } from '@angular/common/http';

@Injectable({
  providedIn: 'root'
})
export class LlmService {
  readonly api_root = 'http://10.40.36.150/';
  readonly model_name='gemma3:4b'
  abortController: AbortController | null;
  constructor(private http: HttpClient) {   
    this.abortController = null; 
   }

  generateScenarios(ac: string, family: string,area:string, type:string): Observable<any> {
    this.abortController = new AbortController();
    const body = { question:ac,testCaseType:type,area:area,family:family}//,messages:[{role:"system",content:"You are a MobiControl Expert. Answer based on the context.\n\nContext: "+context},{role:"user",content:ac}] };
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
        signal: this.abortController?.signal // Pass the abort signal to the fetch request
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
        this.abortController.abort("Request aborted by user."); // assuming you're using AbortController
      } catch (error: any) {
        if (error.name !== 'AbortError') {
          console.error('Unexpected error during abort:', error);
        } else {
          // Optionally log or ignore AbortError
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
