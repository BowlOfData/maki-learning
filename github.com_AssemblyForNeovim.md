- 
  
  
  
  
  

  

  

  

    
    
    
    
  

  

  

  
  

  GitHub - 0xdeadf1sh/AssemblyForNeovim: Small lua script that shows inline assembly in neovim (x64, aarch64) for C, C++, and Rust. · GitHub

  
  
  
  

    
  

  

    

  
  

  
  

    

  

  

    

  

    

    

      

      

    
    
    

      
  
  

      

        

  
  
  
  

  

      

    

  

  
  

    

    
  

  

  

  
  

  
  
  

  

  

  
    
      
      

    
      [Skip to content](#start-of-content)

      
    
      
      

  
  
  

      

        
            

  
  
  

            

                

  
  
  ## Navigation Menu
[](/)Sign inProductsPlatform[GitHubRepository hosting, code review, and collaboration](https://github.com/platform)
- [CopilotAI coding agent for tasks, projects, and automated work](https://github.com/features/copilot)
- Build &amp; Ship[ActionsCI/CD and automation](https://github.com/features/actions)
- [Code QualityQuality analysis, fixes, and enforcement](https://github.com/features/code-quality)
- [CodespacesCloud development environments](https://github.com/features/codespaces)
- Secure[Code SecurityVulnerability detection and remediation](https://github.com/security/advanced-security/code-security)
- [Secret ProtectionSecret scanning and leak prevention](https://github.com/security/advanced-security/secret-protection)
[All Features](https://github.com/features)- DevelopersLearn[Documentation](https://docs.github.com/en)
- [Training](https://learn.github.com/skills)
- [Certifications](https://learn.github.com/credentials)
- Build[Build with Copilot](https://github.com/features/ai)
- [Customize Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-copilot-overview)
- [Integrations](https://github.com/marketplace)
- Explore[Trending repos](https://github.com/trending)
- [GitHub Sponsors](https://github.com/open-source/sponsors)
- [Developer articles](https://github.com/resources/articles)
- Changelog[ChangelogYour source for the latest features, improvements, and fixes across GitHub products, all in one place.](https://github.blog/changelog/)
- BusinessesBy Stage[Enterprises](https://github.com/enterprise)
- [Team](https://github.com/team)
- [Startups](https://github.com/enterprise/startups)
- [Nonprofits](https://github.com/solutions/industry/nonprofits)
- By Industry[Healthcare](https://github.com/solutions/industry/healthcare)
- [Financial services](https://github.com/solutions/industry/financial-services)
- [Manufacturing](https://github.com/solutions/industry/manufacturing)
- [Government](https://github.com/solutions/industry/government)
- [See all industries](https://github.com/solutions/industry)
- Evaluate GitHub[Why GitHub](https://github.com/why-github)
- [Customer Stories](https://github.com/customer-stories)
- [Business insights](https://github.com/solutions/executive-insights)
- [Trust Center](https://github.com/trust-center)
- Add-ons[GitHub Advanced SecurityEnterprise-grade code security](https://github.com/security/advanced-security)
- [Copilot for businessEnterprise-grade AI features](https://github.com/features/copilot/copilot-business)
- [Premium SupportEnterprise-grade 24/7 support](https://github.com/enterprise/premium-support)
- ResourcesLearn &amp; Connect[Documentation](https://docs.github.com/en)
- [Resource center](https://github.com/resources)
- [Blog](https://github.blog/)
- [Events &amp; webinars](https://github.com/resources/events)
- [Community Forum](https://github.com/orgs/community/discussions)
- [Customer Stories](https://github.com/customer-stories)
- [Integrations](https://github.com/marketplace)
- Support[Customer support](https://help.github.com/)
- [Training](https://learn.github.com/skills)
- [GitHub Status](https://www.githubstatus.com/)
- Company[About](https://github.com/about)
- [Partners](https://github.com/partners)
- [Changelog](https://github.blog/changelog/)
- GitHub Universe[GitHub UniverseThe event for developers, by developers — talks, workshops, and what’s next for GitHub.](https://githubuniverse.com/)
- [Pricing](https://github.com/pricing)
Search/Sign inSign upAppearance settings

      
        
  
          
    

          You signed in with another tab or window. Reload to refresh your session.
          You signed out in another tab or window. Reload to refresh your session.
          You switched accounts on another tab or window. Reload to refresh your session.

      
    

Dismiss alert

  

    

  

    

  
    

  
    
      
    

    
    
      
      {{ message }}

    
  

  

    

  
        
    
      
      

    - 

  
  
  0xdeadf1sh
- AssemblyForNeovim
## Repository navigation
- 
- Code
- Issues
- Pull requests1 (1)
- Actions
- Projects
- Security and quality
- Insights
More items

  

    
    

    
      
    

  
  
  -    **AssemblyForNeovim**PublicNotificationsYou must be signed in to change notification settings
- Fork9 (9)
- Star197 (197)You must be signed in to star a repository
## About
Small lua script that shows inline assembly in neovim (x64, aarch64) for C, C++, and Rust.

### Resources
ReadmeUnlicenseActivity### Stars
**197** stars### Watchers
**0** watching### Forks
**9** forksReport repositorymainBranchesTagsGo to fileCodeOpen more actions menu## Latest commit
 ## History
4 Commits4 Commits## Folders and files
NameNameLast commit messageLast commit datelua/asmlua/asm  LICENSELICENSE  README.mdREADME.md  View all files## Repository files navigation
- 
- [README](#)
- [Unlicense license](#)
More items# AssemblyForNeovim

Shows the assembly for C, C++ and Rust code in a floating window.

  
    
    

    2026-10-09.14-16-45.mp4
    
  

  

  

## Install

lazy.nvim:

`{
	"0xdeadf1sh/AssemblyForNeovim",
	config = function()
		require("asm").setup()
	end,
}
`
## Use

- `&lt;leader&gt;a` in normal mode: function under the cursor

- `&lt;leader&gt;a` in visual mode, or `:'&lt;,'&gt;Asm`: selected lines

- In the window: `+`/`-` change `-O` level, `R` reruns, `q` closes

Needs `cc`/`c++` or `rustc`/`cargo` on `PATH`. Uses `compile_commands.json` if it finds one.

## About
Small lua script that shows inline assembly in neovim (x64, aarch64) for C, C++, and Rust.

### Resources
ReadmeUnlicenseActivity### Stars
**197** stars### Watchers
**0** watching### Forks
**9** forksReport repository## Releases
## Packages
## Contributors
## Languages
   

  

    
  

  

  
            
  ## Footer

  

  
    
      
        
    

      
        &copy; 2026 GitHub,&nbsp;Inc.
      
    

    
      ### Footer navigation

      

          - 
            Terms
          

          - 
            Privacy
          

            - 
              Security
            

            - 
              Status
            

          - 
            Community
          

          - 
            Docs
          

          - 
            Contact
          

          
- 
  
    
      Manage cookies
    
  

  - 
    
      
        Do not share my personal information
      
    
  

      
    
  

    

  
    
    

    
      
    

    
    You can’t perform that action at this time.