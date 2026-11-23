import type { AssessmentDetail, AssessmentSummary, DashboardStats, ApprovedCheckMeta, RuntimeSettings } from '../types';

const API_BASE = '/api';

export async function fetchDashboardStats(): Promise<DashboardStats> {
  const res = await fetch(`${API_BASE}/stats`);
  if (!res.ok) throw new Error('Failed to load dashboard statistics');
  return res.json();
}

export async function fetchAssessments(params?: { search?: string; profile?: string }): Promise<AssessmentSummary[]> {
  const url = new URL(`${window.location.origin}${API_BASE}/assessments`);
  if (params?.search) url.searchParams.append('search', params.search);
  if (params?.profile) url.searchParams.append('profile', params.profile);
  
  const res = await fetch(url.toString());
  if (!res.ok) throw new Error('Failed to load assessments');
  return res.json();
}

export async function fetchAssessmentById(id: string): Promise<AssessmentDetail> {
  const res = await fetch(`${API_BASE}/assessments/${id}`);
  if (!res.ok) throw new Error('Assessment not found');
  return res.json();
}

export async function startNewAssessment(data: { url: string; authorized: boolean; profile: string }): Promise<{ id: string; status: string }> {
  const res = await fetch(`${API_BASE}/assessments`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: 'Failed to initiate assessment' }));
    throw new Error(errorData.detail || 'Failed to initiate assessment');
  }
  return res.json();
}

export async function cancelAssessmentRequest(id: string): Promise<void> {
  await fetch(`${API_BASE}/assessments/${id}/cancel`, { method: 'POST' });
}

export async function deleteAssessmentRequest(id: string): Promise<void> {
  const res = await fetch(`${API_BASE}/assessments/${id}`, { method: 'DELETE' });
  if (!res.ok) throw new Error('Failed to delete assessment');
}

export async function fetchApprovedChecks(): Promise<ApprovedCheckMeta[]> {
  const res = await fetch(`${API_BASE}/checks`);
  if (!res.ok) throw new Error('Failed to load check registry');
  return res.json();
}

export async function fetchRuntimeSettings(): Promise<RuntimeSettings> {
  const res = await fetch(`${API_BASE}/settings`);
  if (!res.ok) throw new Error('Failed to load runtime settings');
  return res.json();
}

export function getPdfDownloadUrl(id: string): string {
  return `${API_BASE}/assessments/${id}/pdf`;
}

export function getJsonDownloadUrl(id: string): string {
  return `${API_BASE}/assessments/${id}/json`;
}
