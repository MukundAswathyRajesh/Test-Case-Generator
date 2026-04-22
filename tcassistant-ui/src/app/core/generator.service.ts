import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class GeneratorService {
  private apiUrl='http://127.0.0.1:8000/generate-test-cases';

  constructor(private http: HttpClient) {}

  sendGeneratorInput(payload: any): Observable<any> {
    return this.http.post<any>(this.apiUrl, payload);
  }
}