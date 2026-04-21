resource "aws_iam_policy" "good_policy" {

  name = "limited-policy"

  policy = {
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject"
        ]
        Resource = [
          "arn:aws:s3:::example-bucket/*"
        ]
      }
    ]
  }

}