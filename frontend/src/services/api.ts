import {
  UploadReportResponse,
  UploadResponse,
  DashboardStats,
  ThreatEvent,
  AuditLog,
  TestFixture,
  DemoRunResult,
  ScannerStatus
} from '../types';

const API_BASE = '/api';

/**
 * Extract error detail from a failed response.
 * Handles both JSON error bodies and plain text responses.
 */
async function extractError(response: Response, fallbackMsg: string): Promise<string> {
  try {
    const body = await response.json();
    return body.detail || body.message || fallbackMsg;
  } catch {
    try {
      const text = await response.text();
      return text || fallbackMsg;
    } catch {
      return `${fallbackMsg} (HTTP ${response.status})`;
    }
  }
}

export const api = {
  // ─── Upload API ───────────────────────────────────

  async uploadFile(file: File, documentCategory: string = 'general'): Promise<UploadReportResponse> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('document_category', documentCategory);

    const response = await fetch(`${API_BASE}/uploads`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      const detail = await extractError(response, 'Upload processing failed');
      throw new Error(detail);
    }

    return response.json();
  },

  async getUpload(id: string): Promise<UploadResponse> {
    const response = await fetch(`${API_BASE}/uploads/${id}`);
    if (!response.ok) {
      const detail = await extractError(response, 'Upload record not found');
      throw new Error(detail);
    }
    return response.json();
  },

  async getUploadReport(id: string): Promise<UploadReportResponse> {
    const response = await fetch(`${API_BASE}/uploads/${id}/report`);
    if (!response.ok) {
      const detail = await extractError(response, 'Upload report not found');
      throw new Error(detail);
    }
    return response.json();
  },

  getDownloadUrl(id: string): string {
    return `${API_BASE}/uploads/${id}/download`;
  },

  // ─── Admin SOC Dashboard API ──────────────────────

  async getDashboardStats(): Promise<DashboardStats> {
    const response = await fetch(`${API_BASE}/admin/dashboard`);
    if (!response.ok) {
      const detail = await extractError(response, 'Failed to fetch dashboard metrics');
      throw new Error(detail);
    }
    return response.json();
  },

  async getThreatEvents(severity?: string): Promise<ThreatEvent[]> {
    const url = severity ? `${API_BASE}/admin/threats?severity=${severity}` : `${API_BASE}/admin/threats`;
    const response = await fetch(url);
    if (!response.ok) {
      const detail = await extractError(response, 'Failed to fetch threat events');
      throw new Error(detail);
    }
    return response.json();
  },

  async getAuditLogs(): Promise<AuditLog[]> {
    const response = await fetch(`${API_BASE}/admin/audit-logs`);
    if (!response.ok) {
      const detail = await extractError(response, 'Failed to fetch audit trail');
      throw new Error(detail);
    }
    return response.json();
  },

  async forceQuarantine(id: string): Promise<{ message: string }> {
    const response = await fetch(`${API_BASE}/admin/uploads/${id}/quarantine`, { method: 'POST' });
    if (!response.ok) {
      const detail = await extractError(response, 'Failed to force quarantine');
      throw new Error(detail);
    }
    return response.json();
  },

  async releaseToTrusted(id: string): Promise<{ message: string }> {
    const response = await fetch(`${API_BASE}/admin/uploads/${id}/release`, { method: 'POST' });
    if (!response.ok) {
      const detail = await extractError(response, 'Failed to release file to trusted storage');
      throw new Error(detail);
    }
    return response.json();
  },

  async deleteUpload(id: string): Promise<{ message: string }> {
    const response = await fetch(`${API_BASE}/admin/uploads/${id}`, { method: 'DELETE' });
    if (!response.ok) {
      const detail = await extractError(response, 'Failed to delete upload record');
      throw new Error(detail);
    }
    return response.json();
  },

  // ─── Demo Mode API ────────────────────────────────

  async getDemoFixtures(): Promise<Record<string, TestFixture>> {
    const response = await fetch(`${API_BASE}/demo/fixtures`);
    if (!response.ok) {
      const detail = await extractError(response, 'Failed to fetch test fixtures');
      throw new Error(detail);
    }
    return response.json();
  },

  async runDemoTest(testId: string): Promise<DemoRunResult> {
    const response = await fetch(`${API_BASE}/demo/run/${testId}`, { method: 'POST' });
    if (!response.ok) {
      const detail = await extractError(response, 'Test execution failed');
      throw new Error(detail);
    }
    return response.json();
  },

  async seedDemoData(): Promise<any> {
    const response = await fetch(`${API_BASE}/demo/seed`, { method: 'POST' });
    if (!response.ok) {
      const detail = await extractError(response, 'Failed to seed demo data');
      throw new Error(detail);
    }
    return response.json();
  },

  // ─── Scanner & System Health ──────────────────────

  async getScannerStatus(): Promise<ScannerStatus> {
    const response = await fetch(`${API_BASE}/scanner/status`);
    if (!response.ok) {
      const detail = await extractError(response, 'Failed to fetch scanner status');
      throw new Error(detail);
    }
    return response.json();
  },

  async getHealth(): Promise<{ status: string }> {
    const response = await fetch(`${API_BASE}/health`);
    if (!response.ok) {
      const detail = await extractError(response, 'System offline');
      throw new Error(detail);
    }
    return response.json();
  }
};

