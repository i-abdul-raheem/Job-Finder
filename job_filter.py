#!/usr/bin/env python3
"""
Job Filter Module

Filters and sorts job results based on user criteria.
"""

from typing import List, Dict


class JobFilter:
    """Filters and sorts job results."""
    
    def filter_jobs(self, jobs: List[Dict], area: str, remote_preference: str, field: str) -> List[Dict]:
        """
        Filter jobs based on user criteria.
        
        Args:
            jobs: List of job dictionaries
            area: Preferred area/location
            remote_preference: Remote preference (remote/onsite/any)
            field: Field of work
            
        Returns:
            Filtered and sorted list of jobs
        """
        if not jobs:
            return []
        
        # Apply filters
        filtered_jobs = self._apply_filters(jobs, area, remote_preference, field)
        
        # Sort by relevance
        sorted_jobs = self._sort_by_relevance(filtered_jobs, field)
        
        # Remove duplicates
        unique_jobs = self._remove_duplicates(sorted_jobs)
        
        return unique_jobs
    
    def _apply_filters(self, jobs: List[Dict], area: str, remote_preference: str, field: str) -> List[Dict]:
        """Apply filters to job list."""
        filtered = []
        
        for job in jobs:
            # Check if job matches criteria
            if self._matches_criteria(job, area, remote_preference, field):
                filtered.append(job)
        
        return filtered
    
    def _matches_criteria(self, job: Dict, area: str, remote_preference: str, field: str) -> bool:
        """Check if a job matches the user criteria."""
        
        # Check area/location (skip if area is empty/any)
        if area and area.strip() and area.lower() not in job.get('location', '').lower():
            return False
        
        # Check remote preference
        if remote_preference != 'any':
            job_remote = job.get('remote', 'unknown').lower()
            if remote_preference == 'remote' and job_remote != 'remote':
                return False
            elif remote_preference == 'onsite' and job_remote == 'remote':
                return False
            elif remote_preference == 'hybrid' and job_remote != 'hybrid':
                return False
        
        # Check field relevance
        if field and field.lower() != 'any':
            job_title = job.get('title', '').lower()
            job_field = job.get('field', '').lower()
            field_lower = field.lower()
            
            # Check if field is mentioned in title or job field
            if field_lower not in job_title and field_lower not in job_field:
                return False
        
        return True
    
    def _sort_by_relevance(self, jobs: List[Dict], field: str) -> List[Dict]:
        """Sort jobs by relevance to the field."""
        
        def relevance_score(job):
            score = 0
            title = job.get('title', '').lower()
            job_field = job.get('field', '').lower()
            field_lower = field.lower()
            
            # Higher score for exact matches
            if field_lower in title:
                score += 10
            if field_lower in job_field:
                score += 8
            
            # Bonus for student-specific positions
            if 'student' in title or 'working student' in title:
                score += 5
            
            # Bonus for popular sources
            source = job.get('source', '').lower()
            if source in ['linkedin', 'indeed']:
                score += 2
            
            return score
        
        return sorted(jobs, key=relevance_score, reverse=True)
    
    def _remove_duplicates(self, jobs: List[Dict]) -> List[Dict]:
        """Remove duplicate jobs based on title and company."""
        seen = set()
        unique_jobs = []
        
        for job in jobs:
            # Create a unique identifier
            identifier = f"{job.get('title', '')}_{job.get('company', '')}_{job.get('location', '')}"
            
            if identifier not in seen:
                seen.add(identifier)
                unique_jobs.append(job)
        
        return unique_jobs
    
    def get_job_statistics(self, jobs: List[Dict]) -> Dict:
        """Get statistics about the job results."""
        if not jobs:
            return {
                'total': 0,
                'by_source': {},
                'by_remote': {},
                'by_location': {}
            }
        
        stats = {
            'total': len(jobs),
            'by_source': {},
            'by_remote': {},
            'by_location': {}
        }
        
        for job in jobs:
            # Count by source
            source = job.get('source', 'Unknown')
            stats['by_source'][source] = stats['by_source'].get(source, 0) + 1
            
            # Count by remote preference
            remote = job.get('remote', 'unknown')
            stats['by_remote'][remote] = stats['by_remote'].get(remote, 0) + 1
            
            # Count by location
            location = job.get('location', 'Unknown')
            stats['by_location'][location] = stats['by_location'].get(location, 0) + 1
        
        return stats 