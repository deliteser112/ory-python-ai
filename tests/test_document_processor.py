import pytest
import tempfile
import os
from pathlib import Path
from app.services.document_processor import DocumentProcessor

class TestDocumentProcessor:
    
    @pytest.fixture
    def processor(self):
        return DocumentProcessor()
    
    @pytest.fixture
    def sample_text(self):
        return """
        NON-DISCLOSURE AGREEMENT
        
        This agreement is governed by UAE law and covers confidential information
        related to the technology sector in the Middle East region.
        
        The parties agree to maintain confidentiality of all proprietary information
        shared during the course of this business relationship.
        """
    
    def test_agreement_type_extraction(self, processor, sample_text):
        metadata = processor._extract_metadata(sample_text)
        
        assert metadata['agreement_type'] == 'NDA'
        assert metadata['governing_law'] == 'UAE'
        assert metadata['jurisdiction'] == 'UAE'
        assert metadata['industry'] == 'Technology'
        assert metadata['geography'] == 'Middle East'
        assert metadata['confidence_score'] > 0.5
    
    def test_jurisdiction_extraction(self, processor):
        test_cases = [
            ("This contract is governed by UK law", "UK"),
            ("Under Delaware jurisdiction", "US"),
            ("Singapore law applies", "Singapore"),
            ("German legal framework", "Germany")
        ]
        
        for text, expected in test_cases:
            metadata = processor._extract_metadata(text)
            assert metadata['governing_law'] == expected
    
    def test_industry_extraction(self, processor):
        test_cases = [
            ("Healthcare industry standards", "Healthcare"),
            ("Oil and gas operations", "Oil & Gas"),
            ("Technology sector", "Technology"),
            ("Financial services", "Finance")
        ]
        
        for text, expected in test_cases:
            metadata = processor._extract_metadata(text)
            assert metadata['industry'] == expected
    
    def test_geography_extraction(self, processor):
        test_cases = [
            ("Middle East operations", "Middle East"),
            ("European market", "Europe"),
            ("Asia Pacific region", "Asia Pacific"),
            ("North American business", "North America")
        ]
        
        for text, expected in test_cases:
            metadata = processor._extract_metadata(text)
            assert metadata['geography'] == expected
    
    def test_confidence_scoring(self, processor):
        rich_text = "NDA agreement under UAE law for technology sector in Middle East"
        metadata = processor._extract_metadata(rich_text)
        
        assert metadata['confidence_score'] > 0.7
        
        sparse_text = "This is a generic document"
        metadata = processor._extract_metadata(sparse_text)
        
        assert metadata['confidence_score'] < 0.5
    
    def test_pattern_matching(self, processor):
        assert processor._find_best_match("NDA", processor.agreement_patterns) == "NDA"
        assert processor._find_best_match("Master Service Agreement", processor.agreement_patterns) == "MSA"
        
        assert processor._find_best_match("UAE", processor.jurisdiction_patterns) == "UAE"
        assert processor._find_best_match("United Kingdom", processor.jurisdiction_patterns) == "UK"
        
        assert processor._find_best_match("Technology", processor.industry_patterns) == "Technology"
        assert processor._find_best_match("Oil & Gas", processor.industry_patterns) == "Oil & Gas"
    
    def test_processing_stats(self, processor):
        stats = processor.get_processing_stats()
        
        assert 'supported_formats' in stats
        assert 'max_file_size_mb' in stats
        assert 'extraction_methods' in stats
        assert 'metadata_fields' in stats
        
        assert 'PDF' in stats['supported_formats']
        assert 'DOCX' in stats['supported_formats']
        assert stats['max_file_size_mb'] == 10
    
    def test_no_metadata_extraction(self, processor):
        empty_text = "This is a plain text document with no specific legal terms."
        metadata = processor._extract_metadata(empty_text)
        
        assert metadata['agreement_type'] is None
        assert metadata['governing_law'] is None
        assert metadata['confidence_score'] == 0.0
