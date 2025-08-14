import os
import logging
import re
from typing import Dict, Any, Optional
from pathlib import Path
import PyPDF2
from docx import Document as DocxDocument
from app.core.config import settings

logger = logging.getLogger(__name__)

class DocumentProcessor:
    
    def __init__(self):
        self.agreement_patterns = {
            'NDA': r'\b(?:NDA|Non-Disclosure|Non Disclosure|Confidentiality)\b',
            'MSA': r'\b(?:MSA|Master Service|Master Services)\b',
            'Employment': r'\b(?:Employment|Employment Agreement|Contract of Employment)\b',
            'Lease': r'\b(?:Lease|Lease Agreement|Rental Agreement)\b',
            'Franchise': r'\b(?:Franchise|Franchise Agreement|Franchising)\b',
            'Partnership': r'\b(?:Partnership|Partnership Agreement|Joint Venture)\b',
            'License': r'\b(?:License|Licensing|License Agreement)\b',
            'Purchase': r'\b(?:Purchase|Purchase Agreement|Sales Agreement)\b'
        }
        
        self.jurisdiction_patterns = {
            'UAE': r'\b(?:UAE|United Arab Emirates|Dubai|Abu Dhabi|Sharjah)\b',
            'UK': r'\b(?:UK|United Kingdom|England|Scotland|Wales|British)\b',
            'US': r'\b(?:US|USA|United States|Delaware|New York|California|Texas)\b',
            'Singapore': r'\b(?:Singapore|SG)\b',
            'Hong Kong': r'\b(?:Hong Kong|HK)\b',
            'Germany': r'\b(?:Germany|German|Deutschland)\b',
            'France': r'\b(?:France|French|Français)\b',
            'Australia': r'\b(?:Australia|Australian)\b'
        }
        
        self.industry_patterns = {
            'Technology': r'\b(?:Technology|Software|IT|Information Technology|Digital|AI|Machine Learning)\b',
            'Healthcare': r'\b(?:Healthcare|Medical|Pharmaceutical|Biotech|Health|Medicine)\b',
            'Oil & Gas': r'\b(?:Oil|Gas|Petroleum|Energy|Renewable|Solar|Wind)\b',
            'Finance': r'\b(?:Finance|Banking|Investment|Insurance|Financial|Capital)\b',
            'Real Estate': r'\b(?:Real Estate|Property|Construction|Development|Infrastructure)\b',
            'Manufacturing': r'\b(?:Manufacturing|Industrial|Production|Factory|Assembly)\b',
            'Retail': r'\b(?:Retail|E-commerce|Commerce|Shopping|Consumer)\b',
            'Transportation': r'\b(?:Transportation|Logistics|Shipping|Aviation|Automotive)\b'
        }
        
        self.geography_patterns = {
            'Middle East': r'\b(?:Middle East|Gulf|GCC|Arab|Emirates|Saudi|Qatar|Kuwait)\b',
            'Europe': r'\b(?:Europe|European|EU|Eurozone|Continental)\b',
            'Asia Pacific': r'\b(?:Asia|Asian|Pacific|APAC|ASEAN|Far East)\b',
            'North America': r'\b(?:North America|American|Canadian|Mexican)\b',
            'Africa': r'\b(?:Africa|African|Sub-Saharan|North Africa)\b',
            'Latin America': r'\b(?:Latin America|South America|Caribbean|Central America)\b'
        }

    def process_document(self, file_path: str) -> Dict[str, Any]:
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")
            
            if file_path.suffix.lower() == '.pdf':
                text = self._extract_pdf_text(file_path)
            elif file_path.suffix.lower() == '.docx':
                text = self._extract_docx_text(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_path.suffix}")
            
            metadata = self._extract_metadata(text)
            
            return {
                'raw_text': text,
                'agreement_type': metadata.get('agreement_type'),
                'governing_law': metadata.get('governing_law'),
                'jurisdiction': metadata.get('jurisdiction'),
                'geography': metadata.get('geography'),
                'industry': metadata.get('industry'),
                'confidence_score': metadata.get('confidence_score', 0.0)
            }
            
        except Exception as e:
            logger.error(f"Error processing document {file_path}: {str(e)}")
            raise

    def _extract_pdf_text(self, file_path: Path) -> str:
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except Exception as e:
            logger.error(f"Error extracting PDF text: {str(e)}")
            raise

    def _extract_docx_text(self, file_path: Path) -> str:
        try:
            doc = DocxDocument(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {str(e)}")
            raise

    def _extract_metadata(self, text: str) -> Dict[str, Any]:
        text_upper = text.upper()
        metadata = {}
        confidence_score = 0.0
        
        agreement_type = self._find_best_match(text_upper, self.agreement_patterns)
        if agreement_type:
            metadata['agreement_type'] = agreement_type
            confidence_score += 0.3
        
        jurisdiction = self._find_best_match(text_upper, self.jurisdiction_patterns)
        if jurisdiction:
            metadata['jurisdiction'] = jurisdiction
            metadata['governing_law'] = jurisdiction
            confidence_score += 0.3
        
        industry = self._find_best_match(text_upper, self.industry_patterns)
        if industry:
            metadata['industry'] = industry
            confidence_score += 0.2
        
        geography = self._find_best_match(text_upper, self.geography_patterns)
        if geography:
            metadata['geography'] = geography
            confidence_score += 0.2
        
        metadata['confidence_score'] = min(confidence_score, 1.0)
        return metadata

    def _find_best_match(self, text: str, patterns: Dict[str, str]) -> Optional[str]:
        matches = []
        for key, pattern in patterns.items():
            if re.search(pattern, text, re.IGNORECASE):
                matches.append(key)
        
        if matches:
            return matches[0]
        return None

    def get_processing_stats(self) -> Dict[str, Any]:
        return {
            'supported_formats': ['PDF', 'DOCX'],
            'max_file_size_mb': settings.MAX_FILE_SIZE // (1024 * 1024),
            'extraction_methods': {
                'pdf': 'PyPDF2 text extraction',
                'docx': 'python-docx paragraph extraction'
            },
            'metadata_fields': [
                'agreement_type', 'governing_law', 'jurisdiction', 
                'geography', 'industry'
            ]
        }
