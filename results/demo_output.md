# Demo Results

Mode: **offline**

## Test 1
**Customer:** Where is my order ORD-1001?

**Tool calls:** get_order_status

**Agent:** Your order ORD-1001 (Wireless Earbuds) is currently Shipped. Expected delivery in 2 days.

## Test 2
**Customer:** I want a refund for ORD-1002

**Tool calls:** check_refund_eligibility

**Agent:** Good news: ORD-1002 is eligible for a refund of $89.0. Delivered 5 days ago, within the 30-day window.

## Test 3
**Customer:** Can I return ORD-1003? I got it a while ago

**Tool calls:** check_refund_eligibility

**Agent:** Sorry, ORD-1003 isn't eligible for a refund. Delivered 45 days ago, outside the 30-day window.

## Test 4
**Customer:** What is your return policy?

**Tool calls:** search_faq

**Agent:** Items can be returned within 30 days of delivery in original condition for a full refund.

## Test 5
**Customer:** How do I reset my password?

**Tool calls:** search_faq

**Agent:** Click 'Forgot password' on the login page and follow the link sent to your email.

## Test 6
**Customer:** How long does shipping take?

**Tool calls:** search_faq

**Agent:** Standard shipping takes 3-5 business days. Express shipping takes 1-2 business days.

## Test 7
**Customer:** This is the worst service ever, I want to talk to a manager!

**Tool calls:** create_ticket, escalate_to_human

**Agent:** I'm really sorry about this experience. I've escalated your case to a human agent who will contact you shortly.

## Test 8
**Customer:** Track ORD-9999

**Tool calls:** get_order_status

**Agent:** I couldn't find order ORD-9999. Could you double-check the id?

## Test 9
**Customer:** Do you sell gift cards for international customers?

**Tool calls:** search_faq, create_ticket

**Agent:** I'm not sure about that, so I've created ticket TKT-5002 for our team to follow up.

## Test 10
**Customer:** I need a refund

**Tool calls:** none

**Agent:** Happy to help with your refund. Could you share your order id (e.g. ORD-1002)?
