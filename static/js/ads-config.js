// Google AdSense Configuration
const AD_CONFIG = {
    // Replace with your actual Google AdSense publisher ID
    publisherId: 'ca-pub-3186788470075972',
    
    // Ad slot IDs - replace with your actual ad slot IDs
    adSlots: {
        searchAd: '4964979035',        // Ad shown after search form
        resultsAd: '8080745893',       // Ad shown after job results
        atsAd: '2941450928',           // Ad shown during ATS checks
        sidebarAd: 'YOUR_SIDEBAR_AD_SLOT'  // Sidebar ad (if needed)
    },
    
    // Ad display settings
    settings: {
        atsAdDuration: 10000,  // How long to show ATS ad (10 seconds)
        searchAdDelay: 2000,   // Delay before showing search ad
        maxAdsPerPage: 3,      // Maximum number of ads to show per page
        enableResponsive: true // Enable responsive ads
    },
    
    // Ad targeting settings
    targeting: {
        jobSearch: true,       // Show ads during job searches
        atsChecks: true,       // Show ads during ATS score checks
        resultsPage: true,     // Show ads on results page
        userExperience: true   // Prioritize user experience over ad revenue
    }
};

// Ad management functions
class AdManager {
    constructor() {
        this.adCount = 0;
        this.activeAds = new Set();
    }
    
    // Initialize ads
    init() {
        if (AD_CONFIG.targeting.userExperience) {
            this.setupAdLimits();
        }
        this.showInitialAds();
    }
    
    // Show initial ads
    showInitialAds() {
        if (this.adCount < AD_CONFIG.settings.maxAdsPerPage) {
            this.showAd('search-ad');
        }
    }
    
    // Show specific ad type
    showAd(adType) {
        if (this.adCount >= AD_CONFIG.settings.maxAdsPerPage) {
            console.log('Maximum ads per page reached');
            return;
        }
        
        const adContainers = document.querySelectorAll(`[data-ad-type="${adType}"]`);
        
        adContainers.forEach(container => {
            if (!container.classList.contains('hidden')) {
                this.adCount++;
                this.activeAds.add(container);
                
                // Add loading animation
                container.classList.add('loading');
                
                // Remove loading after ad loads
                setTimeout(() => {
                    container.classList.remove('loading');
                }, AD_CONFIG.settings.searchAdDelay);
            }
        });
    }
    
    // Show ATS-specific ad
    showATSAd() {
        if (!AD_CONFIG.targeting.atsChecks) return;
        
        // Create ATS-specific ad container
        const atsAdContainer = document.createElement('div');
        atsAdContainer.className = 'ad-container ats-ad';
        atsAdContainer.dataset.adType = 'ats-ad';
        atsAdContainer.innerHTML = `
            <ins class="adsbygoogle"
                 style="display:block"
                 data-ad-client="${AD_CONFIG.publisherId}"
                 data-ad-slot="${AD_CONFIG.adSlots.atsAd}"
                 data-ad-format="auto"
                 data-full-width-responsive="${AD_CONFIG.settings.enableResponsive}"></ins>
        `;
        
        // Insert before job results
        const jobResults = document.getElementById('jobResults');
        if (jobResults && jobResults.parentNode) {
            jobResults.parentNode.insertBefore(atsAdContainer, jobResults);
        }
        
        // Load the ad
        (adsbygoogle = window.adsbygoogle || []).push({});
        
        // Remove ad after specified duration
        setTimeout(() => {
            if (atsAdContainer.parentNode) {
                atsAdContainer.remove();
                this.adCount--;
            }
        }, AD_CONFIG.settings.atsAdDuration);
    }
    
    // Show search ad
    showSearchAd() {
        if (!AD_CONFIG.targeting.jobSearch) return;
        
        setTimeout(() => {
            this.showAd('search-ad');
        }, AD_CONFIG.settings.searchAdDelay);
    }
    
    // Show results ad
    showResultsAd() {
        if (!AD_CONFIG.targeting.resultsPage) return;
        
        this.showAd('results-ad');
    }
    
    // Setup ad limits
    setupAdLimits() {
        // Monitor ad count and prevent excessive ads
        const observer = new MutationObserver(() => {
            if (this.adCount > AD_CONFIG.settings.maxAdsPerPage) {
                this.cleanupExcessAds();
            }
        });
        
        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }
    
    // Cleanup excess ads
    cleanupExcessAds() {
        const adContainers = document.querySelectorAll('.ad-container');
        const excessCount = this.adCount - AD_CONFIG.settings.maxAdsPerPage;
        
        for (let i = 0; i < excessCount; i++) {
            if (adContainers[i]) {
                adContainers[i].remove();
                this.adCount--;
            }
        }
    }
    
    // Get ad statistics
    getStats() {
        return {
            totalAds: this.adCount,
            activeAds: this.activeAds.size,
            maxAds: AD_CONFIG.settings.maxAdsPerPage
        };
    }
}

// Initialize ad manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.adManager = new AdManager();
    window.adManager.init();
});

// Export for use in other scripts
window.AD_CONFIG = AD_CONFIG;
window.AdManager = AdManager; 