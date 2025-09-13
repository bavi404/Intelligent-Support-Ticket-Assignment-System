#!/usr/bin/env python3
"""
Intelligent Support Ticket Assignment System
PyCon25 Hackathon Solution

This system optimally assigns support tickets to agents based on:
- Skill matching and expertise levels
- Fair workload distribution
- Ticket priority and urgency
- Agent availability and experience
"""

import json
import re
from typing import Dict, List, Tuple, Any
from datetime import datetime
from dataclasses import dataclass
from collections import defaultdict
import math


@dataclass
class Agent:
    """Agent data structure with computed metrics"""
    agent_id: str
    name: str
    skills: Dict[str, int]
    current_load: int
    availability_status: str
    experience_level: int
    skill_coverage: float = 0.0
    workload_factor: float = 1.0


@dataclass
class Ticket:
    """Ticket data structure with computed metrics"""
    ticket_id: str
    title: str
    description: str
    creation_timestamp: int
    priority_score: float = 0.0
    required_skills: List[str] = None
    urgency_level: str = "medium"


class TicketAssignmentSystem:
    """Intelligent ticket assignment system with multi-criteria optimization"""
    
    def __init__(self, dataset_path: str):
        """Initialize the system with agent and ticket data"""
        self.agents: List[Agent] = []
        self.tickets: List[Ticket] = []
        self.skill_keywords = self._build_skill_keywords_map()
        self.load_data(dataset_path)
        self.compute_agent_metrics()
        
    def _build_skill_keywords_map(self) -> Dict[str, List[str]]:
        """Build comprehensive keyword mapping for skill detection"""
        return {
            # Networking & Infrastructure
            'Networking': ['network', 'vpn', 'connectivity', 'ping', 'route', 'switch', 'router', 'dns', 'dhcp', 'ip address', 'subnet', 'vlan', 'wan', 'lan'],
            'VPN_Troubleshooting': ['vpn', 'tunnel', 'remote access', 'authentication error', 'vpn client', 'concentrator', 'ipsec', 'ssl vpn'],
            'Network_Security': ['firewall', 'security', 'intrusion', 'ids', 'ips', 'malicious', 'breach', 'unauthorized', 'suspicious traffic'],
            'Network_Monitoring': ['monitoring', 'network performance', 'bandwidth', 'latency', 'packet loss', 'traffic analysis', 'snmp'],
            'Switch_Configuration': ['switch', 'port', 'vlan', 'spanning tree', 'trunk', 'access port', 'managed switch'],
            'Routing_Protocols': ['routing', 'ospf', 'bgp', 'rip', 'static route', 'dynamic routing', 'gateway'],
            'Cisco_IOS': ['cisco', 'ios', 'catalyst', 'nexus', 'asa', 'router config'],
            'DNS_Configuration': ['dns', 'domain name', 'nslookup', 'dig', 'dns records', 'propagation', 'nameserver'],
            'Network_Cabling': ['cable', 'ethernet', 'fiber', 'patch panel', 'rj45', 'cat5', 'cat6'],
            
            # Windows & Microsoft Technologies
            'Windows_Server_2022': ['windows server', 'server 2022', 'windows 2022', 'server os', 'windows administration'],
            'Active_Directory': ['active directory', 'ad', 'domain controller', 'group policy', 'gpo', 'ldap', 'kerberos', 'user account', 'security group', 'domain user', 'account lockout'],
            'Microsoft_365': ['microsoft 365', 'm365', 'office 365', 'o365', 'outlook', 'teams', 'sharepoint', 'onedrive', 'exchange'],
            'SharePoint_Online': ['sharepoint', 'sharepoint online', 'collaboration', 'document library', 'site collection', 'permissions', 'sharing'],
            'PowerShell_Scripting': ['powershell', 'script', 'automation', 'cmdlet', 'ps1'],
            'Endpoint_Management': ['endpoint', 'device management', 'mdm', 'intune', 'compliance', 'policy'],
            'Windows_OS': ['windows', 'windows 10', 'windows 11', 'desktop', 'workstation', 'boot', 'registry', 'user profile'],
            'Endpoint_Security': ['endpoint security', 'antivirus', 'malware', 'threat protection', 'quarantine'],
            
            # Virtualization & Cloud
            'Virtualization_VMware': ['vmware', 'virtual machine', 'vm', 'hypervisor', 'vcenter', 'esxi', 'virtualization'],
            'Cloud_AWS': ['aws', 'amazon web services', 'ec2', 's3', 'cloudformation', 'lambda'],
            'Cloud_Azure': ['azure', 'microsoft azure', 'app service', 'azure ad', 'resource group', 'subscription'],
            'Kubernetes_Docker': ['kubernetes', 'k8s', 'docker', 'container', 'pod', 'deployment', 'service'],
            'DevOps_CI_CD': ['devops', 'ci/cd', 'jenkins', 'pipeline', 'build', 'deployment', 'continuous integration'],
            
            # Database & Data
            'Database_SQL': ['database', 'sql', 'sql server', 'query', 'table', 'backup', 'performance', 'connection timeout', 'cpu utilization'],
            'ETL_Processes': ['etl', 'extract', 'transform', 'load', 'data pipeline', 'data warehouse'],
            'Data_Warehousing': ['data warehouse', 'olap', 'dimensional modeling', 'fact table', 'dimension'],
            'PowerBI_Tableau': ['powerbi', 'tableau', 'dashboard', 'visualization', 'reporting', 'analytics'],
            
            # Security
            'Firewall_Configuration': ['firewall', 'rules', 'port', 'access control', 'inbound', 'outbound', 'security group'],
            'Identity_Management': ['identity', 'authentication', 'authorization', 'sso', 'saml', 'oauth', 'access control'],
            'Antivirus_Malware': ['antivirus', 'malware', 'virus', 'trojan', 'spyware', 'adware', 'quarantine', 'scan', 'infection'],
            'Phishing_Analysis': ['phishing', 'email security', 'suspicious email', 'social engineering', 'spam'],
            'Security_Audits': ['audit', 'compliance', 'security review', 'vulnerability', 'assessment'],
            'SIEM_Logging': ['siem', 'log', 'event', 'correlation', 'incident', 'forensic'],
            
            # Hardware & Support
            'Hardware_Diagnostics': ['hardware', 'diagnostic', 'boot', 'bios', 'motherboard', 'power supply', 'memory', 'hard drive', 'ssd', 'fan', 'overheating'],
            'Laptop_Repair': ['laptop', 'notebook', 'screen', 'keyboard', 'battery', 'charging', 'port', 'hinge'],
            'Printer_Troubleshooting': ['printer', 'print', 'queue', 'driver', 'paper jam', 'toner', 'network printer'],
            
            # Operating Systems
            'Linux_Administration': ['linux', 'ubuntu', 'centos', 'redhat', 'bash', 'shell', 'permissions', 'chmod', 'sudo', 'samba', 'file share'],
            'Mac_OS': ['mac', 'macos', 'macbook', 'apple', 'big sur', 'smb', 'afp'],
            
            # Communication & Collaboration
            'Voice_VoIP': ['voip', 'phone', 'voice', 'sip', 'pbx', 'call', 'register', 'dial tone'],
            'SaaS_Integrations': ['saas', 'integration', 'api', 'third party', 'connector', 'sync'],
            'API_Troubleshooting': ['api', 'rest', 'soap', 'web service', 'endpoint', 'json', 'xml'],
            'Web_Server_Apache_Nginx': ['web server', 'apache', 'nginx', 'http', 'https', 'virtual host', '502', '503', '500'],
            'SSL_Certificates': ['ssl', 'tls', 'certificate', 'https', 'encryption', 'ca', 'cert'],
            
            # Scripting & Development
            'Python_Scripting': ['python', 'script', 'automation', 'py', 'pip', 'virtual environment'],
            
            # Licensing & Software
            'Software_Licensing': ['license', 'licensing', 'activation', 'subscription', 'compliance', 'adobe', 'visio', 'autocad']
        }
    
    def load_data(self, dataset_path: str):
        """Load agents and tickets from JSON dataset"""
        with open(dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Load agents
        for agent_data in data['agents']:
            agent = Agent(
                agent_id=agent_data['agent_id'],
                name=agent_data['name'],
                skills=agent_data['skills'],
                current_load=agent_data['current_load'],
                availability_status=agent_data['availability_status'],
                experience_level=agent_data['experience_level']
            )
            self.agents.append(agent)
        
        # Load tickets
        for ticket_data in data['tickets']:
            ticket = Ticket(
                ticket_id=ticket_data['ticket_id'],
                title=ticket_data['title'],
                description=ticket_data['description'],
                creation_timestamp=ticket_data['creation_timestamp']
            )
            self.tickets.append(ticket)
    
    def compute_agent_metrics(self):
        """Compute additional metrics for agents"""
        for agent in self.agents:
            # Calculate skill coverage (breadth of skills)
            agent.skill_coverage = len(agent.skills) / 20.0  # Normalize to max possible skills
            
            # Calculate workload factor (inverse relationship - lower load is better)
            max_load = max(a.current_load for a in self.agents)
            if max_load > 0:
                agent.workload_factor = 1.0 - (agent.current_load / (max_load + 1))
            else:
                agent.workload_factor = 1.0
    
    def extract_required_skills(self, ticket: Ticket) -> List[str]:
        """Extract required skills from ticket description using keyword matching"""
        text = (ticket.title + " " + ticket.description).lower()
        required_skills = []
        
        for skill, keywords in self.skill_keywords.items():
            for keyword in keywords:
                if keyword.lower() in text:
                    required_skills.append(skill)
                    break  # Found at least one keyword for this skill
        
        return list(set(required_skills))  # Remove duplicates
    
    def calculate_priority_score(self, ticket: Ticket) -> float:
        """Calculate priority score based on urgency indicators and business impact"""
        text = (ticket.title + " " + ticket.description).lower()
        priority_score = 5.0  # Base priority
        
        # Critical urgency indicators (high impact)
        critical_keywords = [
            'critical', 'urgent', 'emergency', 'down', 'outage', 'offline', 
            'not working', 'failed', 'failure', 'breach', 'security incident',
            'malware', 'virus', 'attack', 'compromise', 'data loss',
            'business critical', 'production', 'cannot work', 'completely unresponsive'
        ]
        
        # High priority indicators
        high_keywords = [
            'slow', 'performance', 'intermittent', 'affecting multiple',
            'high volume', 'degradation', 'locked', 'suspended',
            'unauthorized', 'suspicious', 'error', 'timeout'
        ]
        
        # Low priority indicators
        low_keywords = [
            'request', 'new user', 'setup', 'standard', 'routine',
            'low urgency', 'low priority', 'when convenient'
        ]
        
        # Time-based urgency (newer tickets get slight priority boost)
        current_time = datetime.now().timestamp()
        age_hours = (current_time - ticket.creation_timestamp) / 3600
        time_factor = max(0.5, 1.0 - (age_hours / 24))  # Decay over 24 hours
        
        # Score adjustments
        for keyword in critical_keywords:
            if keyword in text:
                priority_score += 4.0
                ticket.urgency_level = "critical"
                break
        
        for keyword in high_keywords:
            if keyword in text:
                priority_score += 2.0
                if ticket.urgency_level == "medium":
                    ticket.urgency_level = "high"
                break
        
        for keyword in low_keywords:
            if keyword in text:
                priority_score -= 1.0
                ticket.urgency_level = "low"
                break
        
        # Business impact multipliers
        if any(word in text for word in ['all users', 'entire building', 'company wide', 'public website', 'customer']):
            priority_score *= 1.5
        
        if any(word in text for word in ['single user', 'one user', 'specific user']):
            priority_score *= 0.8
        
        return priority_score * time_factor
    
    def calculate_skill_match_score(self, agent: Agent, required_skills: List[str]) -> float:
        """Calculate how well an agent's skills match the required skills"""
        if not required_skills:
            return 5.0  # Neutral score if no specific skills required
        
        total_skill_score = 0.0
        matched_skills = 0
        
        for skill in required_skills:
            if skill in agent.skills:
                # Use agent's skill level (1-10 scale)
                total_skill_score += agent.skills[skill]
                matched_skills += 1
            else:
                # Penalty for missing required skill
                total_skill_score += 1.0
        
        if matched_skills == 0:
            return 1.0  # Low score if no skills match
        
        # Calculate average skill level for matched skills
        avg_skill_score = total_skill_score / len(required_skills)
        
        # Bonus for having more of the required skills
        skill_coverage_bonus = (matched_skills / len(required_skills)) * 2.0
        
        return avg_skill_score + skill_coverage_bonus
    
    def calculate_assignment_score(self, agent: Agent, ticket: Ticket) -> Tuple[float, str]:
        """Calculate comprehensive assignment score for agent-ticket pair"""
        required_skills = self.extract_required_skills(ticket)
        ticket.required_skills = required_skills
        
        # Core scoring components
        skill_match_score = self.calculate_skill_match_score(agent, required_skills)
        priority_score = self.calculate_priority_score(ticket)
        
        # Agent-specific factors
        experience_factor = agent.experience_level / 12.0  # Normalize to 0-1 scale
        workload_factor = agent.workload_factor
        availability_factor = 1.0 if agent.availability_status == "Available" else 0.1
        
        # Weighted scoring algorithm
        weights = {
            'skill_match': 0.40,      # 40% - Most important
            'workload': 0.25,         # 25% - Load balancing
            'experience': 0.20,       # 20% - Agent capability
            'availability': 0.10,     # 10% - Must be available
            'priority_bonus': 0.05    # 5% - Urgent tickets get slight boost
        }
        
        final_score = (
            skill_match_score * weights['skill_match'] +
            workload_factor * 10 * weights['workload'] +
            experience_factor * 10 * weights['experience'] +
            availability_factor * 10 * weights['availability'] +
            (priority_score / 10) * weights['priority_bonus']
        )
        
        # Generate rationale
        rationale = self._generate_rationale(agent, ticket, skill_match_score, required_skills)
        
        return final_score, rationale
    
    def _generate_rationale(self, agent: Agent, ticket: Ticket, skill_score: float, required_skills: List[str]) -> str:
        """Generate human-readable rationale for assignment"""
        rationale_parts = []
        
        # Agent introduction
        rationale_parts.append(f"Assigned to {agent.name} ({agent.agent_id})")
        
        # Skill matching rationale
        if required_skills:
            matched_skills = []
            for skill in required_skills:
                if skill in agent.skills:
                    skill_level = agent.skills[skill]
                    skill_name = skill.replace('_', ' ').title()
                    matched_skills.append(f"'{skill_name}' ({skill_level})")
            
            if matched_skills:
                if len(matched_skills) > 2:
                    skills_text = ", ".join(matched_skills[:2]) + f" and {len(matched_skills)-2} other relevant skills"
                else:
                    skills_text = " and ".join(matched_skills)
                rationale_parts.append(f"based on expertise in {skills_text}")
        
        # Experience and workload factors
        if agent.experience_level >= 10:
            rationale_parts.append(f"with {agent.experience_level} years of senior-level experience")
        elif agent.experience_level >= 7:
            rationale_parts.append(f"with {agent.experience_level} years of solid experience")
        
        if agent.current_load <= 2:
            rationale_parts.append("and current low workload for optimal focus")
        elif agent.current_load <= 3:
            rationale_parts.append("and manageable current workload")
        
        # Urgency consideration
        if ticket.urgency_level == "critical":
            rationale_parts.append("for this critical issue requiring immediate attention")
        elif ticket.urgency_level == "high":
            rationale_parts.append("for this high-priority issue")
        
        return ". ".join(rationale_parts) + "."
    
    def assign_tickets(self) -> List[Dict[str, Any]]:
        """Assign all tickets to optimal agents"""
        assignments = []
        agent_loads = {agent.agent_id: agent.current_load for agent in self.agents}
        
        # Sort tickets by priority (highest first)
        sorted_tickets = sorted(self.tickets, 
                              key=lambda t: self.calculate_priority_score(t), 
                              reverse=True)
        
        for ticket in sorted_tickets:
            best_agent = None
            best_score = -1
            best_rationale = ""
            
            # Find the best agent for this ticket
            for agent in self.agents:
                if agent.availability_status != "Available":
                    continue
                
                # Update agent's current load for fair distribution
                agent.current_load = agent_loads[agent.agent_id]
                self.compute_agent_metrics()  # Recalculate workload factors
                
                score, rationale = self.calculate_assignment_score(agent, ticket)
                
                if score > best_score:
                    best_score = score
                    best_agent = agent
                    best_rationale = rationale
            
            if best_agent:
                # Assign ticket and update agent load
                assignment = {
                    "ticket_id": ticket.ticket_id,
                    "title": ticket.title,
                    "assigned_agent_id": best_agent.agent_id,
                    "rationale": best_rationale
                }
                assignments.append(assignment)
                
                # Update agent load for next iteration
                agent_loads[best_agent.agent_id] += 1
        
        return assignments
    
    def generate_output(self, assignments: List[Dict[str, Any]], output_path: str):
        """Generate the final output JSON file"""
        output_data = {
            "assignments": assignments,
            "summary": {
                "total_tickets": len(self.tickets),
                "total_agents": len(self.agents),
                "assignments_made": len(assignments),
                "system_info": {
                    "algorithm": "Multi-criteria optimization with skill matching, load balancing, and priority scoring",
                    "weights": {
                        "skill_match": "40%",
                        "workload_balance": "25%",
                        "experience_level": "20%",
                        "availability": "10%",
                        "priority_bonus": "5%"
                    }
                }
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Assignment complete! Generated {len(assignments)} assignments.")
        print(f"📄 Output saved to: {output_path}")
        
        # Print summary statistics
        agent_assignment_counts = defaultdict(int)
        urgency_counts = defaultdict(int)
        
        for assignment in assignments:
            agent_assignment_counts[assignment['assigned_agent_id']] += 1
        
        for ticket in self.tickets:
            self.calculate_priority_score(ticket)  # Ensure urgency_level is set
            urgency_counts[ticket.urgency_level] += 1
        
        print(f"\n📊 Assignment Distribution:")
        for agent_id, count in sorted(agent_assignment_counts.items()):
            agent_name = next(a.name for a in self.agents if a.agent_id == agent_id)
            print(f"  {agent_name} ({agent_id}): {count} tickets")
        
        print(f"\n🚨 Priority Distribution:")
        for urgency, count in sorted(urgency_counts.items()):
            print(f"  {urgency.title()}: {count} tickets")


def main():
    """Main execution function"""
    print("🎯 PyCon25 Hackathon: Intelligent Support Ticket Assignment System")
    print("=" * 60)
    
    try:
        # Initialize the assignment system
        system = TicketAssignmentSystem('dataset.json')
        
        # Perform ticket assignments
        print("🔄 Analyzing tickets and computing optimal assignments...")
        assignments = system.assign_tickets()
        
        # Generate output
        system.generate_output(assignments, 'output_result.json')
        
        print("\n✨ Assignment system completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise


if __name__ == "__main__":
    main()
