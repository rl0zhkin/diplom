// Types are generated from the backend OpenAPI schema at build time (see src/api/schema.d.ts).
// Re-run `npm run generate:types` after changing Pydantic models in backend/app/schemas.
import type { components, paths } from './schema'

export type { components, paths }

export type Schemas = components['schemas']

export type LoginRequest = Schemas['LoginRequest']
export type TokenResponse = Schemas['TokenResponse']
export type User = Schemas['User']
export type Role = Schemas['Role']
export type UserCreate = Schemas['UserCreate']
export type UserUpdate = Schemas['UserUpdate']

export type Review = Schemas['Review']
export type Sentiment = Schemas['Sentiment']
export type ReviewPage = Schemas['Page_Review_']
export type ReviewAnalysis = Schemas['ReviewAnalysis']
export type ProductOption = Schemas['ProductOption']
export type ReviewFilterOptions = Schemas['ReviewFilterOptions']
export type AnalyticsSummary = Schemas['AnalyticsSummary']
export type OwnProductSummary = Schemas['OwnProductSummary']
export type ProductAnalytics = Schemas['ProductAnalytics']
export type ProductDynamicsPoint = Schemas['ProductDynamicsPoint']
export type ThemeExamples = Schemas['ThemeExamples']

export type ComparisonRow = Schemas['ComparisonRow']
export type PricePoint = Schemas['PricePoint']
export type Trend = Schemas['Trend']
export type Anomaly = Schemas['Anomaly']

export type ReportRequest = Schemas['ReportRequest']
export type ReportInfo = Schemas['ReportInfo']
export type Notification = Schemas['Notification']
export type NotificationRule = Schemas['NotificationRule']

export type Marketplace = Schemas['Marketplace']
export type Product = Schemas['Product']
export type MonitoringRule = Schemas['MonitoringRule']
