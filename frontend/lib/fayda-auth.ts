export class FaydaAuth {
  // Use environment variables with fallbacks for development
  private static readonly CLIENT_ID = process.env.NEXT_PUBLIC_FAYDA_CLIENT_ID || 'crXYIYg2cJiNTaw5t-peoPzCRo-3JATNfBd5A86U8t0';
  private static readonly REDIRECT_URI = process.env.NEXT_PUBLIC_FAYDA_REDIRECT_URI || 'http://localhost:3000/callback';
  private static readonly AUTHORIZATION_ENDPOINT = process.env.NEXT_PUBLIC_FAYDA_AUTHORIZATION_ENDPOINT || 'https://esignet.ida.fayda.et/authorize';
  private static readonly API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api';

  /**
   * Generate authorization URL for Fayda login
   */
  static getAuthorizationUrl(state?: string): string {
    if (!state) {
      state = this.generateState();
    }

    const params = new URLSearchParams({
      response_type: 'code',
      client_id: this.CLIENT_ID,
      redirect_uri: this.REDIRECT_URI,
      scope: 'openid profile',
      state: state
    });

    return `${this.AUTHORIZATION_ENDPOINT}?${params.toString()}`;
  }

  /**
   * Redirect to Fayda authorization
   */
  static redirectToFayda(state?: string): void {
    const authUrl = this.getAuthorizationUrl(state);
    window.location.href = authUrl;
  }

  /**
   * Handle OIDC callback
   */
  static async handleCallback(code: string, state: string): Promise<any> {
    try {
      const response = await fetch(`${this.API_BASE_URL}/users/fayda-callback/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ code, state }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Authentication failed');
      }

      return await response.json();
    } catch (error) {
      console.error('Fayda callback error:', error);
      throw error;
    }
  }

  /**
   * Get authorization URL from backend
   */
  static async getAuthUrlFromBackend(): Promise<{ authorization_url: string; state: string }> {
    try {
      const response = await fetch(`${this.API_BASE_URL}/users/fayda-authorize/`);
      
      if (!response.ok) {
        throw new Error('Failed to get authorization URL');
      }

      return await response.json();
    } catch (error) {
      console.error('Error getting auth URL:', error);
      throw error;
    }
  }

  /**
   * Store authentication tokens
   */
  static storeTokens(accessToken: string, refreshToken: string): void {
    localStorage.setItem('access_token', accessToken);
    localStorage.setItem('refresh_token', refreshToken);
  }

  /**
   * Get stored access token
   */
  static getAccessToken(): string | null {
    return localStorage.getItem('access_token');
  }

  /**
   * Get stored refresh token
   */
  static getRefreshToken(): string | null {
    return localStorage.getItem('refresh_token');
  }

  /**
   * Clear stored tokens
   */
  static clearTokens(): void {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }

  /**
   * Check if user is authenticated
   */
  static isAuthenticated(): boolean {
    return !!this.getAccessToken();
  }

  /**
   * Generate random state parameter
   */
  private static generateState(): string {
    const array = new Uint8Array(32);
    crypto.getRandomValues(array);
    return Array.from(array, byte => byte.toString(16).padStart(2, '0')).join('');
  }

  /**
   * Extract code and state from URL
   */
  static extractAuthParams(url: string): { code?: string; state?: string; error?: string } {
    const urlParams = new URLSearchParams(url.split('?')[1]);
    return {
      code: urlParams.get('code') || undefined,
      state: urlParams.get('state') || undefined,
      error: urlParams.get('error') || undefined,
    };
  }
} 