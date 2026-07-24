export type CEFRLevel = "A1" | "A2" | "B1" | "B2" | "C1" | "C2";
export type TargetExam = "none" | "ielts" | "toefl" | "fce" | "cae";

export interface StudentModel {
  id: string;
  user_id: string;
  current_level: CEFRLevel;
  target_level: CEFRLevel;
  target_exam: TargetExam;
  native_language: string;
  daily_minutes: number;
  weak_skill_areas: string[];
  strong_skill_areas: string[];
}

export interface UpdateStudentModelRequest {
  current_level?: CEFRLevel;
  target_level?: CEFRLevel;
  target_exam?: TargetExam;
  daily_minutes?: number;
}
