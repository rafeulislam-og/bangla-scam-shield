import type { PredictionLabel } from '../types/api';

export interface DemoSample {
  id: string;
  label: string;
  categoryHint: PredictionLabel;
  languageTag: string;
  message: string;
  note: string;
}

/**
 * Clearly labelled illustrative demo samples using synthetic placeholder text.
 * Contains NO real personal phone numbers and NO live malicious URLs.
 */
export const DEMO_SAMPLES: DemoSample[] = [
  {
    id: 'demo-safe-bn',
    label: 'Safe (Bangla)',
    categoryHint: 'SAFE',
    languageTag: 'Bangla',
    message: 'ভাই, আজ বিকেলে ৫টার দিকে অফিসের সামনে দেখা হবে? আসার সময় আমার নোটবুকটা নিয়ে এসো।',
    note: 'Illustrative demo sample — everyday personal Bangla message.',
  },
  {
    id: 'demo-safe-banglish',
    label: 'Safe (Banglish)',
    categoryHint: 'SAFE',
    languageTag: 'Banglish',
    message: 'Bhai ami university theke ber hoyechi, 20 minute er moddhe basay pouchabo. Khabar ready rekho.',
    note: 'Illustrative demo sample — everyday Banglish message.',
  },
  {
    id: 'demo-promo-mixed',
    label: 'Promotional (Mixed)',
    categoryHint: 'PROMOTIONAL',
    languageTag: 'Mixed',
    message: 'Special 5GB Internet Offer! মাত্র ৯৯ টাকায় ৫ জিবি (7 days validity)। অফারটি নিতে ডায়াল করুন *000*12# অথবা official app দেখুন। শর্ত প্রযোজ্য।',
    note: 'Illustrative demo sample — code-mixed Bangla + English commercial offer.',
  },
  {
    id: 'demo-scam-bn',
    label: 'Suspicious (Bangla)',
    categoryHint: 'SUSPICIOUS',
    languageTag: 'Bangla',
    message: 'জরুরি সতর্কতা! আপনার বিকাশ একাউন্ট বন্ধ হয়ে যাবে ২৪ ঘণ্টার মধ্যে। একাউন্ট সচল রাখতে এখনই পিন ও ওটিপি দিন এবং ভেরিফাই করুন: http://bkash-kyc-demo.example.invalid/verify',
    note: 'Illustrative demo sample — synthetic phishing alert using an invalid placeholder domain.',
  },
  {
    id: 'demo-scam-banglish',
    label: 'Suspicious (Banglish)',
    categoryHint: 'SUSPICIOUS',
    languageTag: 'Banglish',
    message: 'Congratulations! Apni 50,000 taka lottery puruskar jitechen! Prize claim korte ekhoni 500 tk registration fee send money korun ebong apnar OTP share korun.',
    note: 'Illustrative demo sample — synthetic advance-fee lottery scam.',
  },
  {
    id: 'demo-scam-en',
    label: 'Suspicious (English)',
    categoryHint: 'SUSPICIOUS',
    languageTag: 'English',
    message: 'URGENT: Your mobile wallet will be suspended today. Verify your account immediately with your PIN and OTP at http://198.51.100.24/secure-login before final closure.',
    note: 'Illustrative demo sample — synthetic English credential phishing using RFC 5737 test IP.',
  },
];
