// Auth Types
export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: string;
  farm_name?: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  token: string;
  user: User;
}

export interface RegisterRequest {
  email: string;
  first_name: string;
  last_name: string;
  password: string;
  password_confirm: string;
  role: string;
  farm_name?: string;
}

// Animal Types
export interface Animal {
  id: string;
  animal_id: string;
  name: string;
  species: string;
  breed: string;
  date_of_birth: string;
  weight: number;
  is_active: boolean;
  user_id: string;
  created_at: string;
  updated_at: string;
}

export interface AnimalCreateRequest {
  animal_id: string;
  name: string;
  species: string;
  breed: string;
  date_of_birth: string;
  weight: number;
}

// Health Types
export interface HealthMetric {
  id: string;
  animal: string;
  animal_name?: string;
  body_temperature: number;
  heart_rate: number;
  respiration_rate: number;
  activity_level: number;
  rumination_time: number;
  milk_production_today?: number;
  recorded_at: string;
  created_at: string;
}

export interface HealthAlert {
  id: string;
  animal_id: string;
  alert_type: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  message: string;
  status: 'active' | 'acknowledged' | 'resolved';
  created_at: string;
  acknowledged_at?: string;
  resolved_at?: string;
}

// Milk Types
export interface MilkYield {
  id: string;
  animal: string;
  animal_id: string;
  animal_name: string;
  production_date: string;
  morning_yield: number;
  afternoon_yield: number;
  evening_yield: number;
  total_yield: number;
  recorded_by?: string;
  notes?: string;
  created_at: string;
}

// Pagination
export interface PaginatedResponse<T> {
  count: number;
  next?: string;
  previous?: string;
  results: T[];
}
