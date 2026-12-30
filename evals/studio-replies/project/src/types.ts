export interface Message { id: string; from: "customer" | "studio"; text: string; sentAt: string }
export interface Customer { id: string; firstName: string; language: string; notes: string }
export interface Booking { id: string; className: string; date: string; status: "booked" | "attended" | "cancelled" }
export interface Studio { id: string; city: string; host: string; openingHours: string; firingDays: string; classes: string[] }
