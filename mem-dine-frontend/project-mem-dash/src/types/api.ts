// Request structure
export interface UserCredentials {
    username: string
    password: string
}

// Backend response structure
export interface ApiResponse<T = unknown> {
    status: 'success' | 'error'
    status_code: number
    data: T
}

export interface ApiErrorResponse {
    error: string
}
